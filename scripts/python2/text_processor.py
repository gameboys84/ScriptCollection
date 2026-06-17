#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
text_processor.py
Simple text processing tool
创建时间: 2026-06-17 15:30:24
Python 版本: 2.x

Usage:
    python text_processor.py <filename> [options]

Options:
    -l, --lines      Count lines in file
    -w, --words      Count words in file
    -c, --chars      Count characters in file
    -s, --search     Search for pattern in file

Example:
    python text_processor.py test.txt --lines --words
    python text_processor.py test.txt --search "pattern"
"""

from __future__ import print_function
import os
import sys

# Fix encoding for Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr)

# Get script directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def count_lines(content):
    """Count lines in content"""
    return len(content.splitlines())


def count_words(content):
    """Count words in content"""
    return len(content.split())


def count_chars(content):
    """Count characters in content"""
    return len(content)


def search_pattern(content, pattern):
    """Search for pattern in content (simple string match for Python 2 compatibility)"""
    matches = []
    for i, line in enumerate(content.splitlines(), 1):
        if pattern in line:
            matches.append((i, line))
    return matches


def process_file(filename, count_lines_flag=False, count_words_flag=False,
                 count_chars_flag=False, search_pattern_str=None):
    """
    Process a text file

    Args:
        filename: Path to file
        count_lines_flag: Whether to count lines
        count_words_flag: Whether to count words
        count_chars_flag: Whether to count characters
        search_pattern_str: Pattern to search for

    Returns:
        Dictionary with results
    """
    results = {}

    try:
        with open(filename, 'r') as f:
            content = f.read()
    except IOError as e:
        print("Error: Cannot read file '{}': {}".format(filename, str(e)))
        return None

    if count_lines_flag:
        results['lines'] = count_lines(content)

    if count_words_flag:
        results['words'] = count_words(content)

    if count_chars_flag:
        results['chars'] = count_chars(content)

    if search_pattern_str:
        matches = search_pattern(content, search_pattern_str)
        results['search'] = {
            'pattern': search_pattern_str,
            'matches': matches,
            'count': len(matches)
        }

    return results


def main():
    """Main function"""
    # Parse arguments
    if len(sys.argv) < 2:
        # Default: process this script itself
        filename = os.path.abspath(__file__)
    else:
        filename = sys.argv[1]

    # Check if file exists
    if not os.path.exists(filename):
        print("Error: File not found: {}".format(filename))
        return 1

    # Parse options
    count_lines_flag = '--lines' in sys.argv or '-l' in sys.argv
    count_words_flag = '--words' in sys.argv or '-w' in sys.argv
    count_chars_flag = '--chars' in sys.argv or '-c' in sys.argv

    search_pattern_str = None
    if '--search' in sys.argv or '-s' in sys.argv:
        try:
            idx = sys.argv.index('--search') if '--search' in sys.argv else sys.argv.index('-s')
            if idx + 1 < len(sys.argv):
                search_pattern_str = sys.argv[idx + 1]
        except ValueError:
            pass

    # If no options specified, do all counts
    if not any([count_lines_flag, count_words_flag, count_chars_flag, search_pattern_str]):
        count_lines_flag = True
        count_words_flag = True
        count_chars_flag = True

    # Process file
    print("=" * 60)
    print("Text File Processor (Python 2 Compatible)")
    print("=" * 60)
    print("File: {}".format(filename))
    print("-" * 60)

    results = process_file(filename, count_lines_flag, count_words_flag,
                          count_chars_flag, search_pattern_str)

    if results is None:
        return 1

    if 'lines' in results:
        print("Lines:      {}".format(results['lines']))

    if 'words' in results:
        print("Words:      {}".format(results['words']))

    if 'chars' in results:
        print("Characters: {}".format(results['chars']))

    if 'search' in results:
        search_result = results['search']
        print("-" * 60)
        print("Search for: '{}'".format(search_result['pattern']))
        print("Matches:    {}".format(search_result['count']))
        if search_result['matches']:
            print("Lines:")
            for line_num, line in search_result['matches'][:10]:  # Show first 10 matches
                print("  {}: {}".format(line_num, line.strip()))
            if search_result['count'] > 10:
                print("  ... and {} more".format(search_result['count'] - 10))

    print("=" * 60)
    return 0


if __name__ == '__main__':
    sys.exit(main())
