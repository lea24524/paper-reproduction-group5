# Public Transport Accessibility in Graz

## Project Abstract

This project reproduces a network-based methodology for assessing public transport accessibility using the Python package PtAC and applies it to the city of Graz, Austria.

The analysis combines population distribution data, public transport stop locations, administrative boundaries and an OpenStreetMap street network to calculate SDG indicator 11.2.1.

Accessibility is assessed using network-based walking distances of 500 metres for low-capacity public transport and 1,000 metres for high-capacity public transport.

The objective is to evaluate the proportion of the population with convenient access to public transport and to demonstrate the transferability of the original methodology to a different urban study area.

## 1 Hardware and Environment Requirements

### Hardware Requirements

The following hardware specifications are recommended:

- Processor: Multi-core CPU with at least four logical cores
- RAM: 16 GB recommended
- Storage: Sufficient free disk space for input datasets, street network data and generated outputs
- Internet connection: Required for the initial environment installation and OpenStreetMap network download

###  Software Environment

The workflow was developed and tested on Windows and MacOS using Python 3.10/3.11 and a Conda environment.

The main Python packages are:

| Package | Version |
|---|---|
| Python | 3.10.22 |
| PtAC | 0.1.2a0 |
| OSMnx | 1.9.4 |
| GeoPandas | 0.14.4 |
| Rasterio | 1.3.11 |
| NumPy | 1.26.4 |
| Pandas | 2.2.3 |
| Shapely | 2.0.7 |
| NetworkX | 3.3 |
| Matplotlib | 3.8.4 |

All required Python dependencies are specified in the provided `environment.yml` file.

**Compatibility note:** OSMnx 1.9.4 is used to ensure compatibility with the PtAC implementation. Newer OSMnx versions may not be compatible with the existing workflow.

### Dependency Management

Two dependency management files are provided to support reproducibility:

- **`environment.yml`:** Defines the Conda environment, including the Python version, required Python packages and underlying software dependencies. This is the recommended method for setting up the project environment.
- **`pyproject.toml`:** Defines project metadata, Python version requirements and Python package dependencies according to standard Python packaging conventions.

Conda is used as the primary environment manager because spatial analysis libraries depend on underlying compiled libraries such as GDAL, PROJ and GEOS.

To reproduce the analysis, install the environment using:

```cmd
conda env create -f environment.yml
```

The `pyproject.toml` file provides an additional standardised specification of the Python dependencies. A separate installation using this file is not required when following the Conda setup instructions.

Both dependency management files should be kept consistent when package versions or dependencies are modified.

### Prerequisites

Before creating the Python environment, ensure that the following software is installed:

| Software | Purpose | Download |
|---|---|---|
| Miniconda or Anaconda | Python environment and dependency management | [Miniconda](https://docs.anaconda.com/miniconda/) |
| Visual Studio Code | Development environment for executing the notebooks | [VS Code](https://code.visualstudio.com/) |
| Python extension for VS Code | Python interpreter and environment integration | [Python Extension](https://marketplace.visualstudio.com/items?itemName=ms-python.python) |
| Jupyter extension for VS Code | Execution of Jupyter Notebooks | [Jupyter Extension](https://marketplace.visualstudio.com/items?itemName=ms-toolsai.jupyter) |
| Git | Cloning and updating the GitHub repository | [Git](https://git-scm.com/) |


A separate Python installation is not required, as the appropriate Python version is installed automatically when creating the Conda environment.

### Obtain the Project Repository

Before proceeding, download the project repository by either cloning it using Git or selecting **Code → Download ZIP** on GitHub.

If the repository is downloaded as a ZIP file, extract it to a local directory.

Ensure that the following components are available:

- `environment.yml`
- `pyproject.toml`
- `README.md`
- `scripts/` – containing the Jupyter Notebooks
- `data/` – containing the required input datasets

The original directory structure must be maintained because the notebooks use relative file paths to access input data and save the generated results.

Once the required software and project files are available, proceed with the Python environment creation described in Section 2.

## 2. Create the Python Environment

Open the Miniconda Prompt and navigate to the project root directory:

```cmd
cd /d "PATH_TO_PROJECT_FOLDER"
```

Create the Conda environment using the provided configuration file:

```cmd
conda env create -f environment.yml
```

This step only needs to be performed once.

## 3. Start Visual Studio Code (Windows)

Close all existing VS Code windows before executing the following commands in the Miniconda Prompt:

```cmd
conda activate gis2_ptac
cd /d "PATH_TO_PROJECT_FOLDER"
code .
```

**Important:** Starting VS Code from the activated Conda environment ensures that the required environment variables and GIS libraries are loaded correctly.

Replace `PATH_TO_PROJECT_FOLDER` with the location of your local project directory.

## 4. Run the Jupyter Notebooks

### 4.1 Graz Accessibility Analysis

1. Open `scripts/Graz_accessibility.ipynb`.
2. Click on **Select Kernel** in the upper-right corner.
3. Select the `gis2_ptac` Python environment.
4. Execute all notebook cells in sequential order.

### 4.2 PtAC Calculations

Once `Graz_accessibility.ipynb` has been successfully executed, proceed with the second notebook:

1. Open `scripts/ptac_calculation.ipynb`.
2. Select the same `gis2_ptac` Python environment as the kernel.
3. Execute all notebook cells in sequential order.

**Important:** The notebooks must be executed in the specified order to ensure that the required outputs from the Graz accessibility analysis are available for the subsequent PtAC calculations.

## 5. Accessibility Methodology

Public transport accessibility is calculated using network-based walking distances.

| Transport category | Maximum walking distance |
|---|---:|
| Low-capacity public transport | 500 m |
| High-capacity public transport | 1,000 m |

The proportion of the population with access to public transport is calculated using PtAC.

## 6. Output Files

The accessibility results are stored in the `data/processed/` directory.

| File | Description |
|---|---|
| `graz_network.gpkg` | OpenStreetMap street network |
| `graz_access_low_2026.gpkg` | Low-capacity accessibility results |
| `graz_access_high_2026.gpkg` | High-capacity accessibility results |

The GeoPackage files can be imported into QGIS for further analysis and visualisation.

All other Output Files such as the created graphs and maps are stored in the `output` folder:
| File | Description |
|---|---|
| `boundary_graz_2026.png`| Map of the Graz City boundary |
|  `boundary_network_graz_2026.png`| Map of the Routable Street Network within the City boundary |
| `boundary_network_pop_graz_2026.png`| Map of the Routable Street Network and Population points within the City boundary |
| `boundary_network_stops_2026.png`| Map of the transport stops within the City boundary  |
|  `cumulative_population_share_2026.png`| Graph of the Cumulative Population share and distance to transit |
| `distance_to_transit_graz_2026.png`|Spatial distribution of population points and computed distances to the nearest public transport  |
| `population_distribution_graz_2026.png`| High-capacity accessibility results |


## 7. Data Sources and References

Nieland, S., Goletz, M., Krajzewicz, D. & Palacios Lopez, D. (2025) Introducing PtAC – an open source tool to assess SDG 11.2 using open data. Transportation Research Interdisciplinary Perspectives (32). Elsevier. doi: 10.1016/j.trip.2025.101516. ISSN 2590-1982.

Link to GiT repository for the example code from the paper: https://github.com/DLR-VF/PtAC-examples