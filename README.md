# Project Setup

## Prerequisites

- Miniconda or Anaconda
- Visual Studio Code
- Python and Jupyter extensions for Visual Studio Code

Open the project folder in VS Code and make sure your terminal is located in the project root.

## Starting VS Code (Windows)

To ensure that all Conda environment variables and GIS libraries are loaded correctly, open VS Code from an activated Miniconda Prompt:

```bash
conda activate gis2_ptac
cd /d "PATH_TO_PROJECT_FOLDER"
code .
```

Replace `PATH_TO_PROJECT_FOLDER` with the location of your project folder.

Make sure all existing VS Code windows are closed before executing these commands.

Select the `gis2_ptac` kernel when opening a Jupyter notebook.

## Step 1: Create the Python environment

All required Python packages and their versions are specified in the `environment.yml` file.

To create the Conda environment, run:

```bash
conda env create -f environment.yml
```

This command only needs to be executed once.

## Step 2: Activate the environment

```bash
conda activate gis2_ptac
```

The environment must be activated when starting a new terminal session.

## Step 3: Register the Jupyter kernel

```bash
python -m ipykernel install --user --name gis2_ptac --display-name "Python (GIS2 PtAC)"
```

## Step 4: Select the Jupyter kernel

Open the Jupyter notebook in VS Code and select `Python (GIS2 PtAC)` using the kernel selector in the upper-right corner of the notebook.
