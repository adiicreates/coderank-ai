import requests
import streamlit as st
import plotly.express as px
import pandas as pd

from src.github_api import (
    get_user,
    get_repositories,
    get_commits,
    check_readme
)

from src.analytics import (
    repository_dataframe,
    language_distribution,
    repository_summary,
    analyze_commits,
    analyze_repository_health
)
from src.github_api import get_user, get_repositories, get_commits
from src.analytics import (
    repository_dataframe,
    language_distribution,
    repository_summary,
    analyze_commits
)

st.set_page_config(
    page_title="CodeRank AI",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 CodeRank AI")
st.caption("GitHub Repository Intelligence Dashboard")

st.markdown(
    "Analyze GitHub profiles, repository statistics, "
    "programming languages and project activity."
)

username = st.text_input(
    "Enter GitHub username",
    value="adiicreates"
)

if st.button("Analyze Profile", type="primary"):

    if not username.strip():
        st.warning("Please enter a GitHub username.")

    else:
        try:
            with st.spinner("Analyzing GitHub profile..."):

                username = username.strip()

                user = get_user(username)
                repositories = get_repositories(username)


                readme_statuses = {}

                for repo in repositories:
                    try:
                        commit_df = pd.DataFrame()
                        readme_statuses[repo["name"]] = check_readme(
                            username,
                            repo["name"]
                        )
                    except Exception as error:
                        print(
                            f"README check failed for {repo['name']}: {error}"
                        )
                        readme_statuses[repo["name"]] = None

                health_df = analyze_repository_health(
                    repositories,
                    readme_statuses
                )
                df = repository_dataframe(repositories)
                summary = repository_summary(df)


            # Repository Health Analysis
            st.divider()
            st.subheader("🩺 Repository Health Analysis")

            if not health_df.empty:

                avg_health = round(
                    health_df["Health Score"].mean()
                )

                healthy_count = (
                    health_df["Status"] == "Healthy"
                ).sum()

                health_col1, health_col2 = st.columns(2)

                health_col1.metric(
                    "Average Health Score",
                    f"{avg_health}/100"
                )

                health_col2.metric(
                    "Healthy Repositories",
                    f"{healthy_count}/{len(health_df)}"
                )

                st.dataframe(
                    health_df,
                    width="stretch",
                    hide_index=True
                )

                st.caption(
                    "Health score is a heuristic based on repository "
                    "contents, README, description and recent activity. "
                    "It is not an official GitHub metric."
                )

            else:
                commit_df = pd.DataFrame()
                st.info("No repository health data available.")
                
                commit_results = []

                for repo in repositories:

                    if repo["fork"]:
                        continue

                    try:
                        commits = get_commits(username, repo["name"])
                        analysis = analyze_commits(commits)

                        commit_results.append({
                            "Repository": repo["name"],
                            "Commits (latest 100)": analysis["total_commits"],
                            "Contributors": analysis["contributors"],
                            "Latest Commit": analysis["latest_commit"]
                        })

                    except Exception as error:
                        print(f"Error fetching {repo['name']}: {error}")

                        commit_results.append({
                            "Repository": repo["name"],
                            "Commits (latest 100)": None,
                            "Contributors": None,
                            "Latest Commit": "Unavailable"
                        })

                commit_df = pd.DataFrame(commit_results)

                if not commit_df.empty:
                    commit_df["Commits (latest 100)"] = pd.to_numeric(
                        commit_df["Commits (latest 100)"],
                        errors="coerce"
                    ).astype("Int64")

                    commit_df["Contributors"] = pd.to_numeric(
                        commit_df["Contributors"],
                        errors="coerce"
                    ).astype("Int64")
                    commit_df["Contributors"] = pd.to_numeric(
                    commit_df["Contributors"],
                    errors="coerce"
                    ).astype("Int64")

            st.success(f"Analysis completed for {username}")

            # Profile overview
            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Repositories", summary["total_repos"])
            col2.metric("Stars", summary["total_stars"])
            col3.metric("Forks", summary["total_forks"])
            col4.metric("Original Repos", summary["original_repos"])

            st.divider()

            # Charts
            left, right = st.columns(2)

            with left:
                st.subheader("Programming Languages")

                languages = language_distribution(df)

                if not languages.empty:
                    fig = px.pie(
                        values=languages.values,
                        names=languages.index,
                        hole=0.45,
                        title="Language Distribution"
                    )

                    st.plotly_chart(fig, width="stretch")
                else:
                    st.info("No language data available.")

            with right:
                st.subheader("Repository Popularity")

                if not df.empty:
                    top_repos = df.sort_values(
                        "stars", ascending=False
                    ).head(10)

                    fig = px.bar(
                        top_repos,
                        x="name",
                        y="stars",
                        title="Top 10 Repositories by Stars",
                        labels={
                            "name": "Repository",
                            "stars": "Stars"
                        }
                    )

                    st.plotly_chart(fig, width="stretch")
                else:
                    st.info("No repositories found.")

            # Repository details
            st.divider()
            st.subheader("📁 Repository Details")

            if not df.empty:
                st.dataframe(
                    df.sort_values("stars", ascending=False),
                    width="stretch"
                )
            else:
                st.info("This user has no public repositories.")

            # Commit activity
            st.divider()
            st.subheader("📊 Commit Activity Analysis")

            if not commit_df.empty:
                st.caption(
                    "Commit statistics are based on the latest 100 "
                    "commits fetched per original repository."
                )

                st.dataframe(
                    commit_df,
                    width="stretch"
                )
            else:
                st.info(
                    "No original repositories available "
                    "for commit analysis."
                )

            # GitHub profile information
            st.divider()
            st.subheader("👤 GitHub Profile")

            profile_col1, profile_col2, profile_col3 = st.columns(3)

            profile_col1.metric("Followers", user["followers"])
            profile_col2.metric("Following", user["following"])
            profile_col3.metric(
                "Public Repositories",
                user["public_repos"]
            )

            st.markdown(f"**Profile:** {user['html_url']}")

        except requests.exceptions.HTTPError as error:
            st.error(f"GitHub API error: {error}")

        except Exception as error:
            st.error(f"Analysis failed: {error}")
