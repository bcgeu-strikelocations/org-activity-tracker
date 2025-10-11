# GitHub Organization Activity Tracker

Automated tracking of developer activity across all active bcgov GitHub repositories. Runs weekly via GitHub Actions and generates CSV reports of commits, pull requests, reviews, and other development activities.

## Features

- 🔄 **Automated weekly runs** via GitHub Actions
- 📊 **Tracks all active bcgov repos** (~2,400 repositories)
- 🤖 **Filters out bots** (dependabot, renovate, github-actions, etc.)
- 📝 **CSV output** with proper headers and formatting
- 🎯 **7-day lookback** period for weekly reports
- ⚡ **Performance optimized** (skips archived repos, lazy iteration)
- 📈 **Summary statistics** (events by type, top contributors)

## Installation

1. Install [Poetry](https://python-poetry.org/docs/#installation) (requires Poetry 2.0+)
2. Run `poetry install` to setup the virtual environment

## Configuration

### GitHub Personal Access Token (PAT)

This tool requires a GitHub Personal Access Token to avoid rate limiting.

**Create a Classic Token:**
1. Go to: https://github.com/settings/tokens
2. Generate new token (classic)
3. Expiration: 30 days (or your preference)
4. Scopes: **Leave all unchecked** (no permissions needed for public data)
5. Copy the token
6. Click **"Configure SSO"** next to your token
7. Authorize for `bcgov` organization

**Set the token:**

Create a `.env` file in the project root:
```bash
echo 'GH_API_KEY=your_token_here' > .env
```

_Alternative: Set as environment variable with `export GH_API_KEY="your_token_here"`_

## Running Locally

```bash
# Run with default settings
poetry run tool

# Customize output directory
OUTPUT_DIR=/custom/path poetry run tool
```

Output will be written to `output/activity-YYYY-MM-DD.csv`

## Automated Runs

The tool runs automatically every Sunday at midnight UTC via GitHub Actions. CSV artifacts are retained for 90 days.

**Manual trigger:**
1. Go to the Actions tab
2. Select "Weekly Activity Tracker"
3. Click "Run workflow"

## What's Tracked

**Event Types:**
- PushEvent (direct code contributions)
- PullRequestEvent (PR creation/closure)
- PullRequestReviewEvent (code reviews - approve/reject)
- PullRequestReviewCommentEvent (review comments - if commenting, should be working)

**Note:** Focused on core development activities. Automated events are filtered out for cleaner insights.

**Filters Applied:**
- ✅ Last 7 days only
- ✅ Active repos only (archived repos skipped)
- ✅ Human activity only (bots/automation filtered out)
- ✅ bcgov organization only

## Output Format

**CSV file:** `output/activity-YYYY-MM-DD.csv`

```csv
Repository,Event Type,Actor,Timestamp
bcgov/cas-registration,PushEvent,joshgamache,2025-10-09 21:01:10-07:00
bcgov/cas-registration,PullRequestEvent,joshgamache,2025-10-09 21:01:09-07:00
bcgov/lcfs,PushEvent,prv-proton,2025-10-09 15:28:43-07:00
```

## Configuration Options

### Environment Variables

- `GH_API_KEY` - GitHub Personal Access Token (required)
- `OUTPUT_DIR` - Output directory for CSV files (default: `output`)

### Event Types

To modify which event types are tracked, edit `events_considered` in `src/org_event_filter/main.py`

### Bot Filtering

To add more bot patterns, edit `BOT_PATTERNS` in `src/org_event_filter/main.py`

## Performance

- **Repos processed:** 216 active repos (of ~2,400 total, early termination at inactive repos)
- **Runtime:** ~4 minutes for full run
- **Events found:** ~2,300 events per week (7-day lookback)
- **API efficiency:** Early termination stops at repos with no recent activity
- **Rate limit usage:** ~0.05% of 5000 calls/hour limit

## Development

```bash
# Install dependencies
poetry install

# Run locally
poetry run tool

# Run tests (if added)
poetry run pytest
```

## License

See LICENSE file for details.
