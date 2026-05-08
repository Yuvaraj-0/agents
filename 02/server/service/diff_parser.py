"""
Tool #2: Diff Parser
Parses git patch format to find exactly which lines changed
No external APIs needed - 100% local Python
"""

import re
from typing import Set, List, Dict, Tuple
from dataclasses import dataclass

@dataclass
class ChangedLines:
    """Represents which lines changed in a file"""
    file_path: str
    added_lines: Set[int]      # Line numbers that were added
    removed_lines: Set[int]    # Line numbers that were removed
    modified_lines: Set[int]   # Line numbers that were modified
    
    @property
    def all_changed(self) -> Set[int]:
        """All lines that were added, removed, or modified"""
        return self.added_lines | self.removed_lines | self.modified_lines

class DiffParser:
    """
    Tool #2: Parses unified diff format to find changed lines
    Works offline - pure Python with regex
    
    Example patch input:
    @@ -12,7 +14,6 @@ def my_func():
    -    old_line
    +    new_line
    @@ -25,3 +27,4 @@ return result
    +    print("done")
    
    Parses to: added_lines = {14,27}, removed_lines = {12}, modified_lines = {13}
    """
    
    def parse_patch(self, patch_text: str, file_path: str = "") -> ChangedLines:
        """
        Parse a unified diff patch and return changed line numbers
        
        Args:
            patch_text: Git unified diff format string
            file_path: Optional file path for reference
            
        Returns:
            ChangedLines object with added/removed/modified line numbers
        """
        if not patch_text or patch_text.strip() == '':
            return ChangedLines(file_path, set(), set(), set())
        
        added_lines = set()
        removed_lines = set()
        modified_lines = set()
        
        lines = patch_text.split('\n')
        current_file_line = 0  # Line number in the new file
        
        for line in lines:
            # Parse hunk header: @@ -old_start,old_count +new_start,new_count @@
            if line.startswith('@@'):
                match = re.search(r'\+(\d+)(?:,(\d+))?', line)
                if match:
                    current_file_line = int(match.group(1))
                continue
            
            # Skip context lines (no + or -)
            if not line.startswith(('+', '-')):
                current_file_line += 1
                continue
            
            # Handle added lines
            if line.startswith('+'):
                added_lines.add(current_file_line)
                current_file_line += 1
            
            # Handle removed lines
            elif line.startswith('-'):
                removed_lines.add(current_file_line)
                # Removed lines don't advance the counter
        
        return ChangedLines(
            file_path=file_path,
            added_lines=added_lines,
            removed_lines=removed_lines,
            modified_lines=modified_lines
        )
    
    def parse_multiple_files(self, files_with_patches: Dict[str, str]) -> Dict[str, ChangedLines]:
        """
        Parse multiple files at once
        
        Args:
            files_with_patches: Dict {file_path: patch_text}
            
        Returns:
            Dict {file_path: ChangedLines}
        """
        results = {}
        for file_path, patch_text in files_with_patches.items():
            results[file_path] = self.parse_patch(patch_text, file_path)
        return results
    
    def get_changed_lines_summary(self, changed_lines: ChangedLines) -> str:
        """Generate human-readable summary of changes"""
        parts = []
        
        if changed_lines.added_lines:
            added_sorted = sorted(changed_lines.added_lines)
            added_str = self._format_line_range(added_sorted)
            parts.append(f"➕ Added: {added_str}")
        
        if changed_lines.removed_lines:
            removed_sorted = sorted(changed_lines.removed_lines)
            removed_str = self._format_line_range(removed_sorted)
            parts.append(f"➖ Removed: {removed_str}")
        
        if changed_lines.modified_lines:
            modified_sorted = sorted(changed_lines.modified_lines)
            modified_str = self._format_line_range(modified_sorted)
            parts.append(f"✏️ Modified: {modified_str}")
        
        return " | ".join(parts) if parts else "No changes detected"
    
    def _format_line_range(self, lines: List[int]) -> str:
        """Convert list of lines to readable range string"""
        if not lines:
            return ""
        
        ranges = []
        start = lines[0]
        end = lines[0]
        
        for line in lines[1:]:
            if line == end + 1:
                end = line
            else:
                if start == end:
                    ranges.append(str(start))
                else:
                    ranges.append(f"{start}-{end}")
                start = end = line
        
        if start == end:
            ranges.append(str(start))
        else:
            ranges.append(f"{start}-{end}")
        
        return ", ".join(ranges)
    
    def print_diff_stats(self, changed_lines: ChangedLines):
        """Print statistics about changed lines"""
        print(f"\n📊 Diff Statistics for {changed_lines.file_path}:")
        print(f"   Added: {len(changed_lines.added_lines)} lines")
        print(f"   Removed: {len(changed_lines.removed_lines)} lines")
        print(f"   Modified: {len(changed_lines.modified_lines)} lines")
        print(f"   Total changes: {len(changed_lines.all_changed)} lines")
        
        summary = self.get_changed_lines_summary(changed_lines)
        if summary:
            print(f"   {summary}")


# Quick test for Tool #2
if __name__ == "__main__":
    parser = DiffParser()
    
    # Test with sample patch
    sample_patch = """@@ -12,7 +14,6 @@ def calculate(x, y):
-    old_line_1
-    old_line_2
+    new_line_1
+    new_line_2
     unchanged_line
@@ -25,3 +27,4 @@ return result
+    print("Function completed")
     return result"""
    
    result = parser.parse_patch(sample_patch, "test.py")
    parser.print_diff_stats(result)
    
    # Test edge cases
    print("\n🧪 Testing edge cases:")
    
    # Empty patch
    empty_result = parser.parse_patch("", "empty.py")
    print(f"  Empty patch: {len(empty_result.all_changed)} changes")
    
    # Single line addition
    single_patch = "@@ -1,0 +2,1 @@\n+print('hello')"
    single_result = parser.parse_patch(single_patch, "single.py")
    print(f"  Single addition: lines {sorted(single_result.added_lines)}")