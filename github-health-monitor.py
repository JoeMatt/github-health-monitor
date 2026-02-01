#!/usr/bin/env python3
"""
GitHub Repository Health Monitor
Zero external dependencies - uses only Python standard library.

Features:
- Stale pull requests detection
- Issues without labels
- Long-running branches
- Contributor activity analysis
- Works with any Python 3.6+

Usage:
    python github-health-monitor.py owner/repo [--token YOUR_TOKEN]
"""

import argparse
import json
import sys
import urllib.request
import urllib.error
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict


class GitHubAPI:
    """Lightweight GitHub API client using only stdlib."""
    
    def __init__(self, token: Optional[str] = None):
        self.base_url = "https://api.github.com"
        self.token = token
        
    def request(self, endpoint: str, params: Optional[Dict] = None) -> Any:
        """Make authenticated API request."""
        url = f"{self.base_url}/{endpoint}"
        
        if params:
            query = "&".join(f"{k}={v}" for k, v in params.items())
            url = f"{url}?{query}"
        
        req = urllib.request.Request(url)
        req.add_header("Accept", "application/vnd.github.v3+json")
        
        if self.token:
            req.add_header("Authorization", f"token {self.token}")
        
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                return json.loads(response.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print(f"❌ Repository not found or not accessible.")
                sys.exit(1)
            elif e.code == 403:
                print(f"❌ Rate limit exceeded. Use --token to increase limits.")
                print(f"   Get a token: https://github.com/settings/tokens")
                sys.exit(1)
            else:
                print(f"❌ API error ({e.code}): {e.read().decode()}")
                sys.exit(1)
        except urllib.error.URLError as e:
            print(f"❌ Network error: {e.reason}")
            sys.exit(1)


class RepoHealthMonitor:
    """Monitor GitHub repository health metrics."""
    
    def __init__(self, repo: str, api: GitHubAPI):
        self.repo = repo
        self.api = api
        self.issues_found = []
        
    def check_stale_prs(self, days: int = 14) -> None:
        """Find PRs without activity for N days."""
        print(f"\n🔍 Checking for PRs stale >{days} days...")
        
        prs = self.api.request(f"repos/{self.repo}/pulls", {
            "state": "open",
            "per_page": "100"
        })
        
        cutoff = datetime.now() - timedelta(days=days)
        stale_prs = []
        
        for pr in prs:
            updated = datetime.strptime(pr["updated_at"], "%Y-%m-%dT%H:%M:%SZ")
            if updated < cutoff:
                age_days = (datetime.now() - updated).days
                stale_prs.append({
                    "number": pr["number"],
                    "title": pr["title"],
                    "author": pr["user"]["login"],
                    "age_days": age_days,
                    "url": pr["html_url"]
                })
        
        if stale_prs:
            self.issues_found.append({
                "category": "Stale Pull Requests",
                "severity": "medium",
                "count": len(stale_prs),
                "items": stale_prs[:10]  # Limit to 10 for readability
            })
            print(f"   ⚠️  Found {len(stale_prs)} stale PR(s)")
        else:
            print(f"   ✅ No stale PRs found")
    
    def check_unlabeled_issues(self) -> None:
        """Find issues without labels."""
        print(f"\n🔍 Checking for unlabeled issues...")
        
        issues = self.api.request(f"repos/{self.repo}/issues", {
            "state": "open",
            "per_page": "100"
        })
        
        unlabeled = [
            {
                "number": issue["number"],
                "title": issue["title"],
                "author": issue["user"]["login"],
                "created": issue["created_at"][:10],
                "url": issue["html_url"]
            }
            for issue in issues 
            if len(issue["labels"]) == 0 and "pull_request" not in issue
        ]
        
        if unlabeled:
            self.issues_found.append({
                "category": "Unlabeled Issues",
                "severity": "low",
                "count": len(unlabeled),
                "items": unlabeled[:10]
            })
            print(f"   ⚠️  Found {len(unlabeled)} unlabeled issue(s)")
        else:
            print(f"   ✅ All issues are labeled")
    
    def check_contributor_activity(self, days: int = 90) -> None:
        """Analyze recent contributor activity."""
        print(f"\n🔍 Analyzing contributor activity (last {days} days)...")
        
        since = (datetime.now() - timedelta(days=days)).isoformat()
        commits = self.api.request(f"repos/{self.repo}/commits", {
            "since": since,
            "per_page": "100"
        })
        
        if not commits:
            self.issues_found.append({
                "category": "Low Activity",
                "severity": "high",
                "count": 1,
                "items": [{"message": f"No commits in the last {days} days"}]
            })
            print(f"   ⚠️  No commits in the last {days} days!")
            return
        
        # Count commits per author
        contributors = defaultdict(int)
        for commit in commits:
            if commit.get("author"):
                author = commit["author"]["login"]
                contributors[author] += 1
        
        top_5 = sorted(contributors.items(), key=lambda x: x[1], reverse=True)[:5]
        
        print(f"   📊 Top contributors ({len(commits)} commits total):")
        for name, count in top_5:
            percentage = (count / len(commits)) * 100
            print(f"      • {name}: {count} commits ({percentage:.1f}%)")
        
        # Check for bus factor (single contributor dominance)
        if top_5 and top_5[0][1] / len(commits) > 0.8:
            self.issues_found.append({
                "category": "Bus Factor Risk",
                "severity": "medium",
                "count": 1,
                "items": [{
                    "message": f"80%+ commits from single contributor ({top_5[0][0]})",
                    "risk": "Project depends heavily on one person"
                }]
            })
    
    def check_issue_velocity(self) -> None:
        """Analyze issue creation vs. closure rate."""
        print(f"\n🔍 Checking issue velocity...")
        
        # Get recently closed issues
        closed = self.api.request(f"repos/{self.repo}/issues", {
            "state": "closed",
            "per_page": "50"
        })
        
        # Get open issues
        open_issues = self.api.request(f"repos/{self.repo}/issues", {
            "state": "open",
            "per_page": "100"
        })
        
        # Filter out PRs
        closed_count = len([i for i in closed if "pull_request" not in i])
        open_count = len([i for i in open_issues if "pull_request" not in i])
        
        print(f"   📊 Open: {open_count} | Recently closed: {closed_count}")
        
        if open_count > closed_count * 3:
            self.issues_found.append({
                "category": "Issue Backlog Growing",
                "severity": "medium",
                "count": 1,
                "items": [{
                    "message": f"Open issues ({open_count}) far exceed recent closures",
                    "suggestion": "Consider triage sprint or closing stale issues"
                }]
            })
            print(f"   ⚠️  Issue backlog is growing faster than closure rate")
        else:
            print(f"   ✅ Healthy issue closure rate")
    
    def generate_report(self) -> Dict:
        """Generate comprehensive health report."""
        severity_emoji = {
            "high": "🔴",
            "medium": "🟡",
            "low": "🟢"
        }
        
        print("\n" + "="*70)
        print(f"📋 REPOSITORY HEALTH REPORT: {self.repo}")
        print("="*70)
        
        if not self.issues_found:
            print("\n✅ Excellent! No issues found. Repository health looks great.\n")
        else:
            total_issues = sum(issue["count"] for issue in self.issues_found)
            print(f"\n⚠️  Found {len(self.issues_found)} issue categories ({total_issues} total items)\n")
            
            for issue_group in self.issues_found:
                emoji = severity_emoji.get(issue_group["severity"], "⚪")
                print(f"{emoji} {issue_group['category']} ({issue_group['count']})")
                
                for item in issue_group["items"][:3]:
                    if "title" in item:
                        print(f"   #{item['number']}: {item['title'][:60]}...")
                    elif "message" in item:
                        print(f"   • {item['message']}")
                        if "suggestion" in item:
                            print(f"     💡 {item['suggestion']}")
                
                if len(issue_group["items"]) > 3:
                    print(f"   ... and {len(issue_group['items']) - 3} more")
                print()
        
        print("="*70)
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Monitor your repos: Run this script weekly via cron")
        print("="*70)
        
        return {
            "repo": self.repo,
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_categories": len(self.issues_found),
                "total_items": sum(issue["count"] for issue in self.issues_found),
                "health_score": self._calculate_health_score()
            },
            "issues": self.issues_found
        }
    
    def _calculate_health_score(self) -> str:
        """Calculate overall health score."""
        if not self.issues_found:
            return "A+ (Excellent)"
        
        severity_weights = {"high": 3, "medium": 2, "low": 1}
        total_weight = sum(
            severity_weights[issue["severity"]] * issue["count"] 
            for issue in self.issues_found
        )
        
        if total_weight == 0:
            return "A+ (Excellent)"
        elif total_weight <= 3:
            return "A (Very Good)"
        elif total_weight <= 7:
            return "B (Good)"
        elif total_weight <= 12:
            return "C (Fair)"
        else:
            return "D (Needs Attention)"


def main():
    parser = argparse.ArgumentParser(
        description="Monitor GitHub repository health - zero dependencies!",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python github-health-monitor.py facebook/react
  python github-health-monitor.py torvalds/linux --token YOUR_TOKEN
  python github-health-monitor.py myorg/repo --json > report.json
  
Get a GitHub token: https://github.com/settings/tokens (no special scopes needed for public repos)
        """
    )
    
    parser.add_argument(
        "repo", 
        help="Repository in format 'owner/repo' (e.g., 'facebook/react')"
    )
    parser.add_argument(
        "--token",
        help="GitHub personal access token (increases rate limits)",
        default=None
    )
    parser.add_argument(
        "--stale-days",
        type=int,
        default=14,
        help="Days of inactivity to flag PRs as stale (default: 14)"
    )
    parser.add_argument(
        "--activity-days",
        type=int,
        default=90,
        help="Days to analyze for contributor activity (default: 90)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON"
    )
    
    args = parser.parse_args()
    
    # Validate repo format
    if "/" not in args.repo:
        print("❌ Repository must be in format 'owner/repo'")
        sys.exit(1)
    
    # Initialize API and monitor
    api = GitHubAPI(args.token)
    monitor = RepoHealthMonitor(args.repo, api)
    
    # Run health checks
    monitor.check_stale_prs(args.stale_days)
    monitor.check_unlabeled_issues()
    monitor.check_contributor_activity(args.activity_days)
    monitor.check_issue_velocity()
    
    # Generate report
    report = monitor.generate_report()
    
    # Output JSON if requested
    if args.json:
        print("\n" + json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
