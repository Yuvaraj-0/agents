"""
Phase 1: Basic PR Fetching + Diff Parsing
Integrates Tool #1 (GitHub Fetcher) and Tool #2 (Diff Parser)
"""


from server.service.github_fetcher import GitHubFetcher, PRFile

from server.service.diff_parser import DiffParser, ChangedLines
from typing import Dict, List
import os
from dotenv import load_dotenv

class Phase1Reviewer:
    """
    Phase 1: Combines PR fetching with diff parsing
    Shows which files changed and what lines were modified
    
    This phase demonstrates:
    1. Fetching PR data from GitHub API
    2. Parsing git diff to find changed lines
    3. Basic reporting without analysis
    """
    
    def __init__(self, github_token: str, repo_name: str):
        self.fetcher = GitHubFetcher(github_token, repo_name)
        self.parser = DiffParser()
        
    def analyze_pr(self, pr_number: int) -> Dict:
        """
        Complete Phase 1 analysis of a PR
        
        Returns:
            Dict with PR info, files, and changed lines
        """
        print(f"\n{'='*60}")
        print(f"🔍 PHASE 1: Analyzing PR #{pr_number}")
        print(f"{'='*60}\n")
        
        # Step 1: Fetch PR info using Tool #1
        pr_info = self.fetcher.fetch_pr_info(pr_number)
        if not pr_info:
            return {'error': 'Failed to fetch PR info'}
        
        print(f"📋 PR: {pr_info['title']}")
        print(f"👤 Author: @{pr_info['author']}")
        print(f"📊 Stats: +{pr_info['additions']}/-{pr_info['deletions']} in {pr_info['changed_files']} files\n")
        
        # Step 2: Fetch files using Tool #1
        files = self.fetcher.fetch_pr_files(pr_number)
        
        # Step 3: Parse diffs using Tool #2
        changed_lines_map = {}
        
        print("🔍 Parsing diffs to find changed lines...\n")
        
        for file in files:
            if file.patch:
                changed = self.parser.parse_patch(file.patch, file.filename)
                changed_lines_map[file.filename] = changed
                
                # Show summary for each file
                if changed.all_changed:
                    print(f"📄 {file.filename}")
                    print(f"   {self.parser.get_changed_lines_summary(changed)}")
                    print()
        
        # Step 4: Generate Phase 1 Report
        report = self._generate_report(pr_info, files, changed_lines_map)
        
        return report
    
    def _generate_report(self, pr_info: Dict, files: List[PRFile], 
                        changed_lines_map: Dict[str, ChangedLines]) -> Dict:
        """Generate Phase 1 report"""
        
        report = {
            'pr_number': pr_info['number'],
            'pr_title': pr_info['title'],
            'author': pr_info['author'],
            'total_files': len(files),
            'files_with_changes': len([f for f in files if f.patch]),
            'summary': {
                'total_additions': pr_info['additions'],
                'total_deletions': pr_info['deletions'],
                'total_changed_files': pr_info['changed_files']
            },
            'files': []
        }
        
        for file in files:
            file_info = {
                'filename': file.filename,
                'status': file.status,
                'additions': file.additions,
                'deletions': file.deletions,
                'has_patch': bool(file.patch),
                'changed_lines': None
            }
            
            if file.filename in changed_lines_map:
                cl = changed_lines_map[file.filename]
                file_info['changed_lines'] = {
                    'added': sorted(list(cl.added_lines)),
                    'removed': sorted(list(cl.removed_lines)),
                    'modified': sorted(list(cl.modified_lines)),
                    'total': len(cl.all_changed)
                }
            
            report['files'].append(file_info)
        
        return report
    
    def print_report(self, report: Dict):
        """Print Phase 1 report in readable format"""
        if 'error' in report:
            print(f"❌ Error: {report['error']}")
            return
        
        print(f"\n{'='*60}")
        print(f"📊 PHASE 1 REPORT - PR #{report['pr_number']}")
        print(f"{'='*60}\n")
        
        print(f"📝 Title: {report['pr_title']}")
        print(f"👤 Author: @{report['author']}")
        print(f"📁 Total Files: {report['total_files']}")
        print(f"🔧 Files with changes: {report['files_with_changes']}")
        print(f"📊 Stats: +{report['summary']['total_additions']}/-{report['summary']['total_deletions']}")
        
        print(f"\n📄 File Details:")
        print(f"{'─'*50}")
        
        for file in report['files']:
            status_icon = {
                'added': '➕',
                'modified': '✏️',
                'removed': '➖'
            }.get(file['status'], '📄')
            
            print(f"\n{status_icon} {file['filename']}")
            print(f"   Status: {file['status']}")
            print(f"   Changes: +{file['additions']}/-{file['deletions']}")
            
            if file['changed_lines'] and file['changed_lines']['total'] > 0:
                cl = file['changed_lines']
                parts = []
                if cl['added']:
                    parts.append(f"Added: {self._format_lines(cl['added'])}")
                if cl['removed']:
                    parts.append(f"Removed: {self._format_lines(cl['removed'])}")
                if cl['modified']:
                    parts.append(f"Modified: {self._format_lines(cl['modified'])}")
                
                print(f"   Lines: {' | '.join(parts)}")
        
        print(f"\n{'='*60}")
        print("✅ Phase 1 Complete - Ready for Phase 2")
        print(f"{'='*60}\n")
    
    def _format_lines(self, lines: List[int]) -> str:
        """Format line list for display"""
        if not lines:
            return "none"
        if len(lines) <= 5:
            return ', '.join(map(str, lines))
        return f"{lines[0]}-{lines[-1]} ({len(lines)} lines)"


def main():
    """Main function to run Phase 1"""
    load_dotenv()
    
    # Get configuration from environment
    github_token = os.getenv("GITHUB_TOKEN")
    repo_name = os.getenv("GITHUB_REPO")
    pr_number = os.getenv("PR_NUMBER")
    
    if not github_token:
        print("❌ Please set GITHUB_TOKEN in .env file")
        print("   Get one from: https://github.com/settings/tokens")
        return
    
    if not repo_name:
        print("❌ Please set GITHUB_REPO in .env file")
        print("   Format: username/repository-name")
        return
    
    if not pr_number:
        pr_number = input("Enter PR number to review: ")
    else:
        pr_number = int(pr_number)
    
    # Create Phase 1 reviewer
    reviewer = Phase1Reviewer(github_token, repo_name)
    
    # Run analysis
    report = reviewer.analyze_pr(int(pr_number))
    
    # Print report
    reviewer.print_report(report)


if __name__ == "__main__":
    main()