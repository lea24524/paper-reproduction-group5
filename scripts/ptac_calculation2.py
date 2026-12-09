import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _():
    from pathlib import Path
    import shutil
    import subprocess
    import geopandas as gpd
    import osmnx as ox
    import pandas as pd
    from ptac import accessibility, population
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib_scalebar.scalebar import ScaleBar #needed to install it in my ptac environment python -m pip install matplotlib-scalebar
    import inspect


    return Line2D, Path, ScaleBar, accessibility, gpd, inspect, pd, plt


@app.cell
def _(Path):
    project_root = Path.cwd().parent
    data_dir = project_root / "data"
    output_dir = project_root / "output"
    return (project_root,)


@app.cell
def _(gpd):
    ## maybe actually a function isn't needed?? maybe delete this. 
    def calculating_sdg_from_geopackage (access_low_year, access_high_year, population_points_year):
        """ndflgjdfgkl"""
        df_access_low_year = gpd. read_file("population_points")



        return None 

    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    We are loading the prepared population points geopackage from 2026 and also the prepared accessibility calculation geopackages, low and high for 2026, as Geopandas.
    """)
    return


@app.cell
def _(gpd, project_root):
    df_pop = gpd.read_file(project_root/"data/processed/graz_population_points_2026.gpkg")
    df_access_low = gpd.read_file(project_root/"output/graz_access_low_2026.gpkg")
    df_access_high = gpd.read_file(project_root/"output/graz_access_high_2026.gpkg")
    return df_access_high, df_access_low, df_pop


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    looking at the geopandas we just created
    """)
    return


@app.cell
def _(df_access_low, df_pop):
    df_pop.columns.tolist()
    df_access_low.columns.tolist()
    df_access_low.head(20)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now we are creating a copy and filtering the access_low dataframe to only include population points where a low-capacity transportation stop is reachable within 500m
    The same is done for 1000m and high-capacity transportation stops
    """)
    return


@app.cell
def _(df_access_high, df_access_low):
    df_accessible_500m = df_access_low[
        df_access_low["within_500m"] == True
    ].copy()

    df_accessible_1000m = df_access_high[
        df_access_high["within_1000m"] == True
    ].copy()
    return df_accessible_1000m, df_accessible_500m


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Calculating the percentage of the population that have access to low-capacity public transport within 500 meters using the ptac library and its calculate_sdg function
    """)
    return


@app.cell
def _(accessibility, df_accessible_500m, df_pop):
    sdg_low = accessibility.calculate_sdg(
        df_pop_total= df_pop,
        pop_accessible= df_accessible_500m,
        population_column="pop"
    )

    print(f"{sdg_low*100}% of the population have access to low-capacity public transport within 500 meters.")
    return (sdg_low,)


@app.cell
def _(df_access_low):
    df_access_low["within_500m"].value_counts(dropna=False)
    return


@app.cell
def _(df_access_high):
    df_access_high["within_1000m"].value_counts(dropna=False)
    return


@app.cell
def _(accessibility, df_accessible_1000m, df_accessible_500m, df_pop):
    sdg_low_high = accessibility.calculate_sdg(
        df_pop_total = df_pop,
        pop_accessible = [df_accessible_500m, df_accessible_1000m],
        population_column= "pop"
    )
    print(f"{sdg_low_high*100}% of the population have access to low- and/or high-capacity public transport within 500 and 1000 meters, respectively.")
    return (sdg_low_high,)


@app.cell
def _(df_access_low, df_pop):
    # checking the total population and the accessible population 

    print("Total population:", df_pop["pop"].sum())

    print(
        "Accessible population:",
        df_access_low.loc[df_access_low["within_500m"], "pop"].sum()
    )
    return


@app.cell
def _(accessibility, inspect):
    # looking at the documentation of the calculate_sdg function in the accessibility module

    print(inspect.getsource(accessibility.calculate_sdg))
    return


@app.cell
def _(df_access_low):
    #checking if the population points are all unique

    print("Rows:", len(df_access_low))
    print("Unique population points:", df_access_low["index"].nunique())
    return


@app.cell
def _(df_access_low, df_pop):
    # checking if the population points of df_access_low are all in df_pop

    print("Total population:", df_pop["pop"].sum())
    print("Accessible population:", df_access_low["pop"].sum())

    print("Manual ratio:", 
          df_access_low["pop"].sum() / df_pop["pop"].sum())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    We have calculated the SDG. Now we have to visualize the data and reproduce the figures from the paper.
    """)
    return


@app.cell
def _(df_access_low):
    df_access_low["distance_low_m"].describe()
    return


@app.cell
def _(df_access_high, df_access_low):
    # checking if the indexes of df_access_low and df_access_high are the same

    print(len(df_access_low), len(df_access_high))
    print(df_access_low["index"].equals(df_access_high["index"]))
    return


@app.function
# creating a function for calculating the cumulative shares 
# output: sorted distances and cumulative population share 

def calculating_cumulative_shares (access_low, access_high, pop):
    """ This function calculates the cumulative shares of the population that have access to public transport
        within a certain distance. It combines the two dataframes (access_low and access_high) 
        and calculates the nearest distance to a transport stop for each population point. 
        It then sorts the dataframe by distance and calculates the cumulative population and cumulative percentage of the total population.
        
        INPUTS:
        access_low = dataframe containing 
        access_high = dataframe 
        pop = sum of entire population of the study area

        OUTPUTS:
        dataframe with two columns, the cumulative_percentage (of the population)
        and the nearest distance to a transport stop (distance_nearest_m) """

    # create if statements to check if everything is okay to calculate?
    if not access_low["index"].equals(access_high["index"]):
        raise ValueError("The population point indices do not match!")
    access_combined = access_low.copy()
    access_combined["distance_high_m"] = access_high["distance_high_m"]
    access_combined["distance_nearest_m"] = access_combined[["distance_low_m", "distance_high_m"]].min(axis =1)
    access_sorted = access_combined.sort_values(by = "distance_nearest_m")
    access_sorted["cumulative_population"] = access_sorted["pop"].cumsum()
    access_sorted["cumulative_percentage"] = (access_sorted["cumulative_population"]/pop*100)
    
    cumulative_shares = access_sorted[["cumulative_percentage", "distance_nearest_m"]]

    return cumulative_shares


@app.cell
def _(df_access_high, df_access_low, df_pop):
    ### testing the function 

    cumulative_shares = calculating_cumulative_shares(df_access_low, df_access_high, df_pop["pop"].sum())
    return (cumulative_shares,)


@app.cell
def _(cumulative_shares, plt, project_root):
    ### plotting 2026

    plt.plot(
        cumulative_shares["distance_nearest_m"],
        cumulative_shares["cumulative_percentage"])

    plt.xlabel("Distance to transit (m)")
    plt.ylabel("Cumulative population (%)")
    plt.title("Cumulative population share by distance to public transport 2026")

    plt.savefig(
        project_root/"output/cumulative_population_share_2026.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()
    return


@app.cell
def _(cumulative_shares):
    ### looking at the results 

    cumulative_shares.tail()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To Dos:
    Funktionen schreiben
    das gleiche für 2026


    Karte
    mehrere Kurven
    """)
    return


@app.cell
def _(sdg_low, sdg_low_high):
    print(sdg_low)
    print(sdg_low_high)
    return


@app.cell
def _(df_accessible_1000m, df_accessible_500m, df_pop):
    print(df_pop["pop"].sum())
    print(df_accessible_500m["pop"].sum())
    print(df_accessible_1000m["pop"].sum())
    return


@app.cell
def _(df_accessible_1000m, df_accessible_500m):
    # calculating the overlap of the two dataframes: what is the population that has access to both low- and high-capacity public transport 
    # within 500 and 1000 meters, respectively?

    overlap = df_accessible_500m[
        df_accessible_500m["index"].isin(
            df_accessible_1000m["index"]
        )
    ]

    print(overlap["pop"].sum())
    return


@app.cell
def _(df_accessible_1000m, df_accessible_500m, pd):
    df_accessible_combined = pd.concat([
        df_accessible_500m,
        df_accessible_1000m
    ])
    return (df_accessible_combined,)


@app.cell
def _(df_accessible_combined):
    df_accessible_unique = df_accessible_combined.drop_duplicates(subset="index")
    return (df_accessible_unique,)


@app.cell
def _(df_accessible_unique):
    df_accessible_unique["pop"].sum()
    return


@app.cell
def _(df_accessible_1000m, df_accessible_500m):
    print(df_accessible_500m.columns.tolist())
    print(df_accessible_1000m.columns.tolist())
    return


@app.cell
def _(df_accessible_unique):
    ### visualizing on a map 
    #1. Step: checking the data

    df_accessible_unique.tail(100)
    return


@app.cell
def _(df_accessible_unique):
    df_accessible_unique.crs
    return


@app.cell
def _(df_accessible_unique):
    print(df_accessible_unique.columns.tolist())
    print(df_accessible_unique.shape)
    return


@app.cell
def _(df_accessible_unique):
    df_accessible_unique["within_500m"].value_counts()
    return


@app.cell
def _(df_accessible_unique):
    df_accessible_unique["within_1000m"].value_counts()
    return


@app.cell
def _(df_accessible_unique):
    print(df_accessible_unique["within_1000m"].value_counts(dropna=False))
    return


@app.cell
def _(df_access_high):
    print(df_access_high["within_1000m"].value_counts(dropna=False))
    return


@app.cell
def _(df_access_high, df_access_low):
    print(df_access_low["index"].equals(df_access_high["index"]))
    return


@app.cell
def _(df_access_low, df_accessible_unique):
    print(len(df_accessible_unique))
    print(len(df_access_low))
    return


@app.cell
def _(df_access_low, df_accessible_unique):
    print(df_accessible_unique["index"].isin(df_access_low["index"]).all())
    return


@app.cell
def _(df_access_high, df_access_low):
    print("Low capacity:", len(df_access_low))
    print("High capacity:", len(df_access_high))
    return


@app.cell
def _(df_accessible_unique):
    print(df_accessible_unique["pop"].sum())
    return


@app.cell
def _(df_pop):
    print(df_pop["pop"].sum())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Visualizing the Accessibility

    First making sure all the layers we are plotting are in the same coordinate reference system
    """)
    return


@app.cell
def _(gpd, project_root):
    boundary = gpd.read_file(project_root/"data/processed/graz_boundary.gpkg")
    return (boundary,)


@app.cell
def _(boundary, df_pop):
    df_pop.crs == boundary.crs
    return


@app.cell
def _(boundary):
    boundary.crs 
    return


@app.cell
def _(stops):
    stops.crs
    return


@app.cell
def _(gpd):
    stops_2026 = gpd.read_file("data/processed/haltestellen_graz_kategorien.gpkg")
    return (stops_2026,)


@app.cell
def _(gpd):
    network = gpd.read_file("data/processed/graz_network.gpkg")
    return (network,)


@app.cell
def _(network):
    network.crs
    return


@app.cell
def _(boundary, df_pop_2026, network, stops_2026):
    ### making sure they are all in the same crs
    boundary_utm = boundary.to_crs("EPSG:32632")
    pop_utm = df_pop_2026.to_crs("EPSG:32632")
    stops_2026_utm = stops_2026.to_crs("EPSG:32632")
    network_utm = network.to_crs("EPSG:32632")
    return boundary_utm, network_utm, pop_utm, stops_2026_utm


@app.cell
def _(boundary_utm, network_utm, pop_utm, stops_2026_utm):
    print("Boundary:")
    print(boundary_utm.total_bounds)

    print("Population:")
    print(pop_utm.total_bounds)

    print("Stops:")
    print(stops_2026_utm.total_bounds)

    print("Network:")
    print(network_utm.total_bounds)
    return


@app.cell
def _(ScaleBar, boundary_utm, plt):
    ## plotting just the city boundary 

    fig_boundary, ax_boundary = plt.subplots(figsize=(8,8))

    ax_boundary.set_aspect("equal")

    boundary_utm.plot(
        ax=ax_boundary,
        facecolor="lightgrey",
        edgecolor="grey",
        linewidth=1.2
    )

    scalebar_boundary = ScaleBar(
        dx=1,
        units="m",
        location="lower right"
    )

    ax_boundary.add_artist(scalebar_boundary)

    fig_boundary.savefig("output/boundary_graz_2026.png", dpi=300, bbox_inches="tight")

    plt.show()
    return


@app.cell
def _(ScaleBar, boundary_utm, network_utm, plt):
    ## plotting city boundary + routable street network 
    ## maybe still remove the routable street network outside the boundary?

    fig_network, ax_network = plt.subplots(figsize=(8,8))

    ax_network.set_aspect("equal")

    boundary_utm.plot(
        ax=ax_network,
        facecolor="lightgrey",
        edgecolor="grey",
        linewidth=1.2,
        zorder = 1
    )

    network_utm.plot(
        ax = ax_network,
        color = "grey",
        linewidth = 0.3,
        alpha = 0.8,
        zorder = 2 
    )

    scalebar_network = ScaleBar(
        dx=1,
        units="m",
        location="lower right"
    )

    ax_network.add_artist(scalebar_network)

    fig_network.savefig("output/boundary_network_graz_2026.png", dpi=300, bbox_inches="tight")

    plt.show()
    return


@app.cell
def _(ScaleBar, boundary_utm, network_utm, plt, stops_high, stops_low):
    # plotting the city boundary + network + stops 

    fig_stops, ax_stops = plt.subplots(figsize=(8,8))

    ax_stops.set_aspect("equal")

    boundary_utm.plot(
        ax=ax_stops,
        facecolor="lightgrey",
        edgecolor="grey",
        linewidth=1.2,
        zorder = 1
    )

    network_utm.plot(
        ax = ax_stops,
        color = "grey",
        linewidth = 0.3,
        alpha = 0.8,
        zorder = 2 
    )

    stops_low.plot(
        ax = ax_stops,
        markersize = 4,
        color = "navy",
        zorder = 3
    )

    stops_high.plot(
        ax = ax_stops,
        markersize = 4,
        color = "turquoise",
        zorder = 5
    )


    scalebar_stops = ScaleBar(
        dx=1,
        units="m",
        location="lower right"
    )

    ax_stops.add_artist(scalebar_stops)

    fig_stops.savefig("output/boundary_network_stops_2026.png", dpi=300, bbox_inches="tight")

    plt.show()
    return


@app.cell
def _(ScaleBar, boundary_utm, network_utm, plt, pop_utm):
    # plotting the boundary + network + population 


    fig_pop, ax_pop = plt.subplots(figsize=(8,8))

    ax_pop.set_aspect("equal")

    boundary_utm.plot(
        ax=ax_pop,
        facecolor="none",
        edgecolor="black",
        linewidth=1,
        zorder = 3
    )

    network_utm.plot(
        ax = ax_pop,
        color = "grey",
        linewidth = 0.3,
        alpha = 0.3,
        zorder = 2
    )

    pop_utm.plot(
        ax = ax_pop,
        column="pop",
        cmap="OrRd",
        markersize=5,
        legend=True,
        zorder = 1
    )


    scalebar_pop = ScaleBar(
        dx=1,
        units="m",
        location="lower right"
    )

    ax_pop.add_artist(scalebar_pop)

    fig_pop.savefig("output/boundary_network_pop_graz_2026.png", dpi=300, bbox_inches="tight")

    plt.show()
    return


@app.cell
def _(
    Line2D,
    ScaleBar,
    boundary_utm,
    fig_dist,
    network_utm,
    plt,
    pop_utm,
    stops_high,
    stops_low,
):
    # plotting boundary, network, population, stops 

    fig1, ax_test = plt.subplots(figsize=(8, 8))

    network_utm.plot(
        ax = ax_test,
        color = "lightgrey",
        linewidth = 0.3,
        alpha = 0.3,
        zorder = 2
    )

    pop_utm.plot(
        ax=ax_test,
        column="pop",
        cmap="OrRd",
        markersize=5,
        legend=True,
        zorder = 1
    )

    boundary_utm.plot(
        ax=ax_test,
        facecolor="none",
        edgecolor="black",
        linewidth=1.2,
        zorder = 3
    )

    stops_low.plot(
        ax = ax_test,
        markersize = 4,
        color = "navy",
        zorder = 4
    )

    stops_high.plot(
        ax = ax_test,
        markersize = 4,
        color = "aqua",
        zorder = 5
    )


    ax_test.set_title("Population distribution in Graz, 2026")

    legend_elements = [
        Line2D([0], [0], marker="o", color="w",
               markerfacecolor="navy", markersize=6,
               label="Low capacity"),
        Line2D([0], [0], marker="o", color="w",
               markerfacecolor="aqua", markersize=6,
               label="High capacity")
    ]

    ax_test.legend(handles=legend_elements, loc="upper right")

    scalebar = ScaleBar(
        dx=1,
        units="m",
        location="lower right"
    )

    ax_test.add_artist(scalebar)

    fig_dist.savefig("output/population_distribution_graz_2026.png", dpi=300, bbox_inches="tight")

    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    there are some high capacity stops that don't make sense? Close to the Schlossberg? What are those?
    """)
    return


@app.cell
def _(stops_2026_utm):
    ### checking to see the stops dataframe to see how we can display low- and high-capacity stops with different colours. 

    print(stops_2026_utm.columns.tolist())
    return


@app.cell
def _(stops_2026_utm):
    print(stops_2026_utm.head())
    return


@app.cell
def _(stops_2026_utm):
    print(stops_2026_utm["kapazitaet"].value_counts(dropna=False))
    return


@app.cell
def _(stops_2026_utm):
    stops_low = stops_2026_utm[stops_2026_utm["kapazitaet"] == "niedrig"]
    stops_high = stops_2026_utm[stops_2026_utm["kapazitaet"] == "hoch"]
    return stops_high, stops_low


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now time to plot the other figure, where the distance to transit is visualized, not just the population points.
    """)
    return


@app.cell
def _(df_access_high_2026, df_access_low_2026):
    df_distance_2026 = df_access_low_2026.copy()

    df_distance_2026["distance_high_m"] = (
        df_access_high_2026["distance_high_m"].to_numpy()
    )
    return (df_distance_2026,)


@app.cell
def _(df_distance_2026):
    print(df_distance_2026[
        ["distance_low_m", "distance_high_m"]
    ].describe())
    return


@app.cell
def _(df_distance_2026):
    # for every population point, compares the two distances and keeps the smaller one

    df_distance_2026["distance_nearest_m"] = (
        df_distance_2026[["distance_low_m", "distance_high_m"]].min(axis=1)
    )
    return


@app.cell
def _(df_distance_2026, pd):
    ## creating intervals for the distance_nearest_m column, so that we can display them in different categories on the map 
    bins = [0, 150, 250, 350, 600, 1000, 6500]
    labels = ["0 - 150", "150 - 250", "250 - 350", "350 - 600", "600 - 1000", "1000 - 6500"]

    df_distance_2026["distance_category"] = pd.cut(
        df_distance_2026["distance_nearest_m"], bins = bins, labels = labels, include_lowest=True
    )
    return


@app.cell
def _(df_distance_2026):
    df_distance_2026.describe(include = "all")
    return


@app.cell
def _(df_distance_2026):
    print(df_distance_2026["distance_category"].value_counts().sort_index())
    return


@app.cell
def _(
    Line2D,
    ScaleBar,
    boundary_utm,
    df_distance_2026,
    network_utm,
    plt,
    stops_2026_utm,
):
    fig_dist, ax_dist = plt.subplots(figsize=(8, 8))

    network_utm.plot(
        ax=ax_dist, 
        color="lightgrey", 
        linewidth=0.3,
        alpha = 0.3,
        zorder = 2
        )

    df_distance_2026.plot(
        ax=ax_dist,
        column="distance_category",
        categorical = True,
        cmap = "Blues",
        markersize=5,
        legend=True,
        legend_kwds={"title": "Distance to transit (m)"},
        zorder = 1

    )

    distance_legend = ax_dist.get_legend()

    boundary_utm.plot(
        ax=ax_dist,
        facecolor="none",
        edgecolor="black",
        linewidth=1.2,
        zorder = 3
    )

    stops_2026_utm.plot(
        ax = ax_dist,
        markersize = 3,
        color = "black",
        zorder = 4
    )

    ax_dist.set_title("Distance to Nearest Public Transport Stop – Graz 2026")
    ax_dist.set_axis_off()

    scalebar2 = ScaleBar(
        dx=1,
        units="m",
        location="lower left"
    )
    ax_dist.add_artist(scalebar2)

    stop_legend = [
        Line2D(
            [0], [0],
            marker="o",
            color="w",
            markerfacecolor="black",
            markersize=5,
            label="Public transport stops"
        )
    ]
    ax_dist.legend(handles=stop_legend, loc="upper right")
    ax_dist.add_artist(distance_legend)

    fig_dist.savefig("output/distance_to_transit_graz_2026.png", dpi=300, bbox_inches="tight")
    plt.show()
    return (fig_dist,)


@app.cell
def _():
    ## saving the figure in the output

    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    What is going on in the top left corner?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    next step try not a continuous colour scale but thresholds? or logarithmic scale?
    """)
    return


if __name__ == "__main__":
    app.run()
