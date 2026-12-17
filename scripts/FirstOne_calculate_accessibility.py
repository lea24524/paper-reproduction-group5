from pathlib import Path
import shutil
import subprocess

import geopandas as gpd
import osmnx as ox
import pandas as pd
from ptac import accessibility, population

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
OUTPUT = ROOT / "output"
OUTPUT.mkdir(exist_ok=True)

# Run the bundled UrMoAC jar directly on Windows. This avoids PtAC 0.8.0's
# command-string quoting and Java-option-order problems on Windows paths.
_urmoac_args = None


def build_windows_urmoac_request(epsg, number_of_threads, date, start_time, timestamp):
    global _urmoac_args
    java = shutil.which("java")
    if java is None:
        raise RuntimeError("Java was not found on PATH.")
    jar = Path(accessibility.__file__).parent / "urmoacjar" / "UrMoAC.jar"
    if not jar.exists():
        raise FileNotFoundError(f"UrMoAC jar not found: {jar}")
    ptac_temp = Path.home() / ".ptac"
    _urmoac_args = [
        java,
        "-Xmx12g",
        "-jar",
        str(jar),
        "--from",
        str(ptac_temp / f"{timestamp}_origins.wkt"),
        "--shortest",
        "--to",
        str(ptac_temp / f"{timestamp}_destinations.wkt"),
        "--mode",
        "foot",
        "--time",
        str(int(start_time)),
        "--epsg",
        str(epsg),
        "--od-output",
        str(ptac_temp / f"{timestamp}_sdg_output.csv"),
        "--verbose",
        "--threads",
        str(number_of_threads),
        "--dropprevious",
        "--date",
        str(date),
        "--net",
        str(ptac_temp / f"{timestamp}_network.wkt"),
    ]
    return "UrMoAC will run directly through subprocess."


def run_urmoac_subprocess(_command):
    if _urmoac_args is None:
        raise RuntimeError("PtAC did not prepare a UrMoAC command.")
    completed = subprocess.run(_urmoac_args, check=False)
    if completed.returncode != 0:
        raise RuntimeError(f"UrMoAC exited with code {completed.returncode}.")
    return completed.returncode


def distance_to_closest_windows_compatible(**kwargs):
    original_system = accessibility.os.system
    accessibility.build_request = build_windows_urmoac_request
    accessibility.os.system = run_urmoac_subprocess
    try:
        return accessibility.distance_to_closest(**kwargs)
    finally:
        accessibility.os.system = original_system


# Study boundary (PtAC expects the boundary in WGS84).
boundary = gpd.read_file(
    RAW / "Verwaltungsgrenzen_Graz_Stadtgrenze" / "Verwaltungsgrenzen_Graz_Stadtgrenze.shp"
).to_crs("EPSG:4326")
if boundary.empty or boundary.geometry.is_empty.any():
    raise ValueError("The Graz boundary is empty or contains empty geometries.")

# Prepared stops, classified in the project as hoch/niedrig.
stops = gpd.read_file(PROCESSED / "haltestellen_graz_kategorien.gpkg")
if "kapazitaet" not in stops.columns:
    raise ValueError("Stop dataset has no 'kapazitaet' field.")
stops = stops.to_crs("EPSG:4326")
stops_low = stops.loc[stops["kapazitaet"].str.lower() == "niedrig"].copy()
stops_high = stops.loc[stops["kapazitaet"].str.lower() == "hoch"].copy()
if stops_low.empty or stops_high.empty:
    raise ValueError("Expected both 'niedrig' and 'hoch' stop categories.")

# Reuse the saved network if available. Otherwise download it with the current
# OSMnx 2.x bbox API; the route network is the same walkable OSM network.
network_path = PROCESSED / "graz_network.gpkg"
if network_path.exists():
    network_gdf = gpd.read_file(network_path)
else:
    west, south, east, north = boundary.total_bounds
    graph = ox.graph_from_bbox(
        bbox=(west, south, east, north),
        network_type="walk",
        simplify=False,
    )
    network_gdf = ox.graph_to_gdfs(graph, nodes=False, edges=True)
    network_gdf.to_file(network_path, driver="GPKG", index=True)
print(f"Walk network ready: {network_path} ({len(network_gdf):,} edges)")

summary_rows = []
population_rasters = {
    2024: PROCESSED / "graz_pop_2024.tif",
    2026: PROCESSED / "graz_pop_2026.tif",
}

for year, raster_path in population_rasters.items():
    if not raster_path.exists():
        raise FileNotFoundError(raster_path)

    # Same raster-to-pixel-centroid conversion used in the PtAC examples.
    population_points = population.raster_to_points(path=str(raster_path))
    # Keep only population centroids inside the official Graz study boundary.
    population_points = gpd.sjoin(
        population_points,
        boundary[["geometry"]],
        how="inner",
        predicate="within",
    ).drop(columns=["index_right"]).reset_index(drop=True)
    if population_points.empty:
        raise ValueError(f"No positive population points inside Graz for {year}.")
    if population_points["pop"].isna().any() or (population_points["pop"] < 0).any():
        raise ValueError(f"Invalid population values in {raster_path.name}.")

    points_path = PROCESSED / f"graz_population_points_{year}.gpkg"
    population_points.to_file(points_path, driver="GPKG", index=False)
    print(
        f"{year}: {len(population_points):,} positive population points; "
        f"population sum={population_points['pop'].sum():,.2f}"
    )

    # Route without PtAC's cutoff filters to retain the full distance for each
    # origin; apply the paper's thresholds afterwards to calculate access shares.
    access_low = distance_to_closest_windows_compatible(
        start_geometries=population_points,
        destination_geometries=stops_low,
        boundary_geometries=boundary,
        network_gdf=network_gdf,
        number_of_threads=4,
        verbose=1,
    )
    access_high = distance_to_closest_windows_compatible(
        start_geometries=population_points,
        destination_geometries=stops_high,
        boundary_geometries=boundary,
        network_gdf=network_gdf,
        number_of_threads=4,
        verbose=1,
    )

    access_low = access_low.rename(columns={"distance_pt": "distance_low_m"})
    access_high = access_high.rename(columns={"distance_pt": "distance_high_m"})
    access_low["within_500m"] = (
        access_low["distance_low_m"].notna() & (access_low["distance_low_m"] <= 500)
    )
    access_high["within_1000m"] = (
        access_high["distance_high_m"].notna() & (access_high["distance_high_m"] <= 1000)
    )

    low_path = OUTPUT / f"graz_access_low_{year}.gpkg"
    high_path = OUTPUT / f"graz_access_high_{year}.gpkg"
    access_low.to_file(low_path, driver="GPKG", index=False)
    access_high.to_file(high_path, driver="GPKG", index=False)

    low_accessible = access_low.loc[access_low["within_500m"]].copy()
    high_accessible = access_high.loc[access_high["within_1000m"]].copy()
    low_share = accessibility.calculate_sdg(
        df_pop_total=population_points,
        pop_accessible=low_accessible,
        population_column="pop",
    )
    high_share = accessibility.calculate_sdg(
        df_pop_total=population_points,
        pop_accessible=high_accessible,
        population_column="pop",
    )
    combined_share = accessibility.calculate_sdg(
        df_pop_total=population_points,
        pop_accessible=[low_accessible, high_accessible],
        population_column="pop",
    )

    summary_rows.append(
        {
            "population_year": year,
            "origin_points": len(population_points),
            "total_population": float(population_points["pop"].sum()),
            "low_stops": len(stops_low),
            "high_stops": len(stops_high),
            "low_origins_within_500m": len(low_accessible),
            "population_within_500m_low": float(low_accessible["pop"].sum()),
            "share_within_500m_low_pct": 100 * low_share,
            "high_origins_within_1000m": len(high_accessible),
            "population_within_1000m_high": float(high_accessible["pop"].sum()),
            "share_within_1000m_high_pct": 100 * high_share,
            "share_with_access_to_either_pct": 100 * combined_share,
        }
    )
    print(f"Saved full low-capacity distances: {low_path}")
    print(f"Saved full high-capacity distances: {high_path}")

summary_path = OUTPUT / "graz_accessibility_summary.csv"
pd.DataFrame(summary_rows).to_csv(summary_path, index=False)
print(f"Saved summary: {summary_path}")
print(pd.DataFrame(summary_rows).to_string(index=False))
