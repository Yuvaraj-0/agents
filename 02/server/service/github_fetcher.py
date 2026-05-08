"""
Tool #1: GitHub API Wrapper
Fetches PR data from GitHub repository
Requires: GitHub token (free from github.com/settings/tokens)
"""

from github import Github, GithubException
from typing import Dict, List, Optional
from dataclasses import dataclass
import os

@dataclass
class PRFile:
    """Represents a file in a Pull Request"""
    filename: str
    status: str  # 'added', 'modified', 'removed'
    additions: int
    deletions: int
    patch: str
    raw_content: Optional[str] = None
    sha: Optional[str] = None

class GitHubFetcher:
    """
    Tool #1: Fetches PR data from GitHub
    No external dependencies beyond PyGithub
    """
    
    def __init__(self, token: str, repo_name: str):
        """
        Initialize GitHub connection
        
        Args:
            token: GitHub personal access token (free from github.com/settings/tokens)
            repo_name: Repository in format "owner/repo" (e.g., "user/myproject")
        """
        self.token = token
        self.repo_name = repo_name
        self.github = Github(token)
        self.repo = self.github.get_repo(repo_name)
    
    def fetch_pr_info(self, pr_number: int) -> Dict:
        """
        Fetch basic PR information
        
        Returns:
            Dict with PR title, description, author, etc.
        """
        try:
            pr = self.repo.get_pull(pr_number)
            
            return {
                'number': pr.number,
                'title': pr.title,
                'description': pr.body or '',
                'author': pr.user.login,
                'state': pr.state,
                'created_at': pr.created_at.isoformat(),
                'updated_at': pr.updated_at.isoformat(),
                'additions': pr.additions,
                'deletions': pr.deletions,
                'changed_files': pr.changed_files,
                'head_sha': pr.head.sha,  # Latest commit SHA
                'base_sha': pr.base.sha,
                'is_draft': pr.draft,
                'labels': [label.name for label in pr.labels]
            }
            
        except GithubException as e:
            print(f"❌ Failed to fetch PR #{pr_number}: {e}")
            return {}
    
    def fetch_pr_files(self, pr_number: int) -> List[PRFile]:
        """
        Fetch all files changed in the PR with their content
        
        Returns:
            List of PRFile objects containing file metadata and content
        """
        try:
            pr = self.repo.get_pull(pr_number)
            files = []
            
            print(f"📁 Fetching files for PR #{pr_number}...")
            
            for file in pr.get_files():
                pr_file = PRFile(
                    filename=file.filename,
                    status=file.status,
                    additions=file.additions,
                    deletions=file.deletions,
                    patch=file.patch or ''
                )
                
                # Fetch actual file content if file wasn't deleted
                if file.status != 'removed':
                    try:
                        content = self.repo.get_contents(
                            file.filename, 
                            ref=pr.head.sha
                        )
                        pr_file.raw_content = content.decoded_content.decode('utf-8')
                        pr_file.sha = content.sha
                    except Exception as e:
                        print(f"⚠️  Could not fetch content for {file.filename}: {e}")
                        pr_file.raw_content = ''
                else:
                    pr_file.raw_content = ''
                
                files.append(pr_file)
                
                # Print progress
                print(f"   → {file.filename} ({file.status}: +{file.additions}/-{file.deletions})")
            
            print(f"✅ Fetched {len(files)} files")
            return files
            
        except GithubException as e:
            print(f"❌ Failed to fetch files for PR #{pr_number}: {e}")
            return []
    
    def test_connection(self) -> bool:
        """Test if GitHub connection is working"""
        try:
            # Try to get repo info
            self.repo.name
            print(f"✅ Connected to repository: {self.repo_name}")
            return True
        except GithubException as e:
            print(f"❌ Failed to connect: {e}")
            return False


# Quick test for Tool #1
if __name__ == "__main__":
    # Test with environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    token = os.getenv("GITHUB_TOKEN")
    repo = os.getenv("GITHUB_REPO")
    
    if token and repo:
        fetcher = GitHubFetcher(token, repo)
        
        if fetcher.test_connection():
            # Fetch PR #1 to test
            pr_info = fetcher.fetch_pr_info(1)
            print(f"\n📋 PR Info: {pr_info.get('title', 'N/A')}")
            
            files = fetcher.fetch_pr_files(1)
            print(f"\n📄 Found {len(files)} files")