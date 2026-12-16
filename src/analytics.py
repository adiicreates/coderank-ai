
import pandas as pd


def repository_dataframe(repositories):

    columns = [
        "name",
        "stars",
        "forks",
        "language",
        "size",
        "updated",
        "fork"
    ]

    data = []

    for repo in repositories:
        data.append({
            "name": repo["name"],
            "stars": repo["stargazers_count"],
            "forks": repo["forks_count"],
            "language": repo["language"] or "Other",
            "size": repo["size"],
            "updated": repo["updated_at"],
            "fork": repo["fork"]
        })

    return pd.DataFrame(data, columns=columns)


def language_distribution(df):

    if df.empty:
        return pd.Series(dtype="int64")

    return df["language"].value_counts()


def repository_summary(df):

    if df.empty:
        return {
            "total_repos": 0,
            "total_stars": 0,
            "total_forks": 0,
            "original_repos": 0,
            "forked_repos": 0
        }

    return {
        "total_repos": len(df),
        "total_stars": int(df["stars"].sum()),
        "total_forks": int(df["forks"].sum()),
        "original_repos": int((~df["fork"]).sum()),
        "forked_repos": int(df["fork"].sum())
    }


def analyze_commits(commits):

    if not commits:
        return {
            "total_commits": 0,
            "contributors": 0,
            "latest_commit": "No commits found",
            "monthly_activity": pd.Series(dtype="int64")
        }

    dates = []
    contributors = set()

    for item in commits:

        commit_data = item.get("commit", {})
        author_data = commit_data.get("author") or {}

        date = author_data.get("date")

        if date:
            dates.append(date)

        author = item.get("author")

        if author and author.get("login"):
            contributors.add(author["login"])

    if dates:

        date_series = pd.to_datetime(
            pd.Series(dates),
            utc=True,
            errors="coerce"
        ).dropna()

        monthly_activity = (
            date_series.dt.strftime("%Y-%m")
            .value_counts()
            .sort_index()
        )

        latest_commit = (
            date_series.max().strftime("%d %b %Y")
            if not date_series.empty
            else "Date unavailable"
        )

    else:
        monthly_activity = pd.Series(dtype="int64")
        latest_commit = "Date unavailable"

    return {
        "total_commits": len(commits),
        "contributors": len(contributors),
        "latest_commit": latest_commit,
        "monthly_activity": monthly_activity
    }

def analyze_repository_health(repositories, readme_statuses):

    results = []

    now = pd.Timestamp.now(tz="UTC")

    for repo in repositories:

        score = 100
        issues = []

        # Check whether repository contains code/files
        is_empty = repo.get("size", 0) == 0

        if is_empty:
            score -= 40
            issues.append("Empty repository")

        # Check README
        has_readme = readme_statuses.get(repo["name"])

        if has_readme is False:
            score -= 20
            issues.append("README missing")

        elif has_readme is None:
            issues.append("README status unavailable")

        # Check description
        has_description = bool(repo.get("description"))

        if not has_description:
            score -= 10
            issues.append("Description missing")

        # Check recent activity
        pushed_at = repo.get("pushed_at")

        if pushed_at:
            last_pushed = pd.to_datetime(
                pushed_at,
                utc=True,
                errors="coerce"
            )
        else:
            last_pushed = pd.NaT

        if pd.isna(last_pushed):
            days_inactive = None
            issues.append("Activity date unavailable")

        else:
            days_inactive = (now - last_pushed).days

            if days_inactive > 365:
                score -= 20
                issues.append("Inactive for over 1 year")

            elif days_inactive > 180:
                score -= 10
                issues.append("Inactive for over 6 months")

        score = max(0, score)

        if score >= 80:
            status = "Healthy"
        elif score >= 50:
            status = "Needs Improvement"
        else:
            status = "Poor"

        results.append({
            "Repository": repo["name"],
            "Health Score": score,
            "Status": status,
            "Empty": is_empty,
            "README": (
                "Present" if has_readme is True
                else "Missing" if has_readme is False
                else "Unknown"
            ),
            "Description": "Present" if has_description else "Missing",
            "Days Since Last Push": days_inactive,
            "Issues": ", ".join(issues) if issues else "No major issues"
        })

    return pd.DataFrame(results)
