# Github Organization Activity Tracker

A small set of scripts allowing to watch and save activity on github repos


## Installation

1. Install [poetry](https://python-poetry.org/docs/#installation)
1. Run `poetry install` to setup the virtual environment.
   <br>
   We recommended to [set the virtual environment in the local folder](https://python-poetry.org/docs/configuration/#virtualenvsin-project) for easier management, reset and configuration of the IDE

## Running the script

1. Create a github token (classic or fine grained) with your personal account. The token doesn't need any permissions, the tool only executes public api requests.
1. You can tweak the lookup parameters (events, repos) in `main.py`
1. Run the tool: `poetry run tool`. Output will be printed to the console in CSV format
