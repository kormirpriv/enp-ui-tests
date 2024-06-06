import pytest
import os

def process_test_results(file_path):
    results_dict = {}

    with open(file_path, 'r') as f:
        for line in f.readlines():
            # Extract relevant parts of the line
            parts = line.strip().split(", ")
            test_name = parts[0].split(": ")[1]
            test_case_id = parts[1].split(": ")[1]
            outcome = parts[2].split(": ")[1]

            # Check if Test Case ID is 'None'
            if test_case_id != 'None':
                # Create or update the dictionary entry
                results_dict[test_case_id] = {
                    "outcome": outcome,
                    "test_point_id": None  # Placeholder, as requested
                }

    return results_dict