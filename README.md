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

### GitHub Personal Access Token (PAT)

Create a GitHub Personal Access Token:
1. Go to: https://github.com/settings/tokens
2. Generate new token (classic)
3. Expiration: 30 days
4. Scopes: Leave all unchecked
5. Copy the token
6. Click "Configure SSO" next to your token
7. Authorize for `bcgov` organization

Create a `.env` file with your token:
```bash
echo 'GH_API_KEY=your_token_here' > .env
```
