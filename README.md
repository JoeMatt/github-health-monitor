# GitHub Repository Health Monitor

Automated health monitoring for GitHub repositories. Catch stale pull requests, unlabeled issues, and team bottlenecks before they kill your momentum.

**Zero dependencies** • **Python 3.6+** • **MIT License**

## Features

- 🔍 **Stale PR Detection** - Find pull requests without activity for N days
- 🏷️ **Smart Issue Triage** - Automatically flag unlabeled issues and high-priority bugs
- 📊 **Velocity Analytics** - Track contributor patterns and issue closure rates
- 🎯 **Bus Factor Detection** - Alert when a single contributor dominates commits
- ⚡ **Real-time Monitoring** - Run via cron, CI/CD pipelines, or on-demand
- 🔗 **CI/CD Integration** - Use as a GitHub Actions step or standalone script

## Installation

```bash
# Clone the repository
git clone https://github.com/JoeMatt/github-health-monitor.git
cd github-health-monitor

# Run directly (no dependencies!)
python3 github-health-monitor.py owner/repo

# Or make it executable
chmod +x github-health-monitor.py
./github-health-monitor.py owner/repo
```

## Quick Start

### Basic Usage

```bash
# Check a public repository
python3 github-health-monitor.py facebook/react

# Check your own repository (requires authentication for private repos)
python3 github-health-monitor.py your-org/your-repo --token YOUR_GITHUB_TOKEN
```

### Output

```
🔍 Checking for PRs stale >14 days...
⚠️  Found 50 stale PR(s)

🔍 Checking for unlabeled issues...
⚠️  Found 2 unlabeled issue(s)

🔍 Analyzing contributor activity (last 90 days)...
📊 Top contributors (100 commits total):
   • eps1lon: 25 commits (25.0%)
   • sebmarkbage: 17 commits (17.0%)
   • josephsavona: 11 commits (11.0%)

🔍 Checking issue velocity...
📊 Open: 32 | Recently closed: 13
✅ Healthy issue closure rate

════════════════════════════════════════════════
📋 REPOSITORY HEALTH REPORT: facebook/react
════════════════════════════════════════════════

⚠️  Found 2 issue categories (52 total items)

🟡 Stale Pull Requests (50)
   #35544: Bump tar from 2.2.1 to 2.2.2...
   #35538: Fix ReDoS vulnerability...
   #35517: [Fizz] Start adding template tags...

🟢 Unlabeled Issues (2)
   #35639: Test Issue from Deep Hunt...

🟢 Health Score: B (Good)
```

## Configuration

### Command-line Arguments

```bash
python3 github-health-monitor.py OWNER/REPO [OPTIONS]

Options:
  --token TOKEN          GitHub API token (for private repos + higher rate limits)
  --stale-days N         Days before PR is considered stale (default: 14)
  --format json          Output as JSON (default: human-readable)
  --help                 Show this help message
```

### Examples

```bash
# Check facebook/react for PRs stale >21 days
python3 github-health-monitor.py facebook/react --stale-days 21

# Get JSON output for parsing
python3 github-health-monitor.py my-org/repo --token $GITHUB_TOKEN --format json

# Run locally with private repo
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxx python3 github-health-monitor.py my-org/private-repo
```

## Getting Your GitHub Token

1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `repo`, `read:org`
4. Copy the token and use it with `--token YOUR_TOKEN`

**Why get a token?**
- Public API: 60 requests/hour (unauthenticated)
- Authenticated: 5,000 requests/hour
- Required for: Private repositories

## Use Cases

### 1. Monitor Your Team's Repo

```bash
# Weekly monitoring via cron
0 9 * * 1 python3 /path/to/github-health-monitor.py your-org/your-repo --token $GITHUB_TOKEN
```

### 2. CI/CD Health Check

```bash
# Add to your GitHub Actions workflow
- name: Check Repository Health
  run: |
    python3 github-health-monitor.py ${{ github.repository }} --token ${{ secrets.GITHUB_TOKEN }}
```

### 3. Monitor Multiple Repos

```bash
#!/bin/bash
for repo in org/repo1 org/repo2 org/repo3; do
    echo "=== Monitoring $repo ==="
    python3 github-health-monitor.py $repo --token $GITHUB_TOKEN
done
```

## What It Checks

### Stale Pull Requests
- Finds open PRs with no commits/comments for N days
- Shows: PR number, title, author, age, URL
- **Action**: Merge or close abandoned PRs

### Unlabeled Issues
- Identifies issues without any labels
- **Action**: Add labels for triage and organization

### Contributor Activity
- Analyzes commits over the last 90 days
- Shows: Top contributors, commit distribution, percentage contribution
- **Action**: Identify bus factor and knowledge concentration

### Issue Velocity
- Tracks open vs. recently-closed issues
- Calculates closure rate
- **Action**: Monitor team capacity

### Branch Age
- Finds long-running branches that should be merged/deleted
- **Action**: Keep repository clean and reduce cognitive load

## API Details

This script uses the **GitHub REST API v3**:
- https://api.github.com/repos/{owner}/{repo}/pulls
- https://api.github.com/repos/{owner}/{repo}/issues
- https://api.github.com/repos/{owner}/{repo}/commits

All requests include:
- Proper Accept headers for GitHub API v3
- Optional authentication for higher rate limits
- Error handling for common failures (404, 403, network errors)

## Troubleshooting

### "Repository not found or not accessible" (404)
- Check the owner/repo format
- Verify the repository exists and is public (or you have access)

### "Rate limit exceeded" (403)
- Use `--token YOUR_GITHUB_TOKEN` to increase limits from 60 to 5,000 requests/hour
- Get a token: https://github.com/settings/tokens

### "Network error"
- Check your internet connection
- GitHub API might be temporarily down
- Try again in a few moments

## Performance

- **Execution time**: 2-5 seconds (depending on repo size and internet)
- **API calls**: ~6-8 requests per run
- **Data stored**: None (reads only, no side effects)

## Architecture

This script uses **zero external dependencies**:
- Only Python standard library (`urllib`, `json`, `datetime`)
- Works with Python 3.6+
- ~300 lines of clean, readable code
- Perfect for serverless functions, CI/CD pipelines, or local monitoring

## Requirements

- Python 3.6 or later
- Internet connection (to reach api.github.com)
- GitHub API token (optional, for private repos and higher rate limits)

## License

MIT License - See LICENSE file for details

## Author

Built for portfolio showcase by **YoungBasilik** ([GitHub](https://github.com/JoeMatt))

## Contributing

Found a bug or want to add a feature? 
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation above

---

**Want to integrate this with your team?** Customize it for your needs and run it via:
- ⏰ Scheduled cron jobs
- 🔄 CI/CD pipelines (GitHub Actions, GitLab CI, etc.)
- 📊 Monitoring dashboards
- 🔔 Slack notifications (pipe the output!)

Happy monitoring! 🚀
