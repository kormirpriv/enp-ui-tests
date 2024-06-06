import requests
import json
from tests.devops_test_integration import helper
import logging
from pathlib import Path
from requests.exceptions import HTTPError
from collections import deque
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

def suite_id_collection(data):
    """
    gathers suite ids from a give response

    param data: the data that contains a list of suite ids
    """
    suite_id_queue = deque()
    for i in data['value']:
        if i['suiteType'] == 'dynamicTestSuite':
            suite_id_queue.append(i['id'])
    return suite_id_queue

def fetch_suite_ids(url, header, plan_id):
    url = url + f'{plan_id}' + '/suites?api-version=6.0'
    try:
        response = requests.get(url=url, headers=header)
        suite_ids = suite_id_collection(response.json())
        return suite_ids
    except HTTPError as http_Err:
        logger.error(f"Failed to get suite ids. Status Code: {http_Err}")
    except Exception as err:
        logger.error(f"An error occurred: {err}")
    return None

def point_id_collection(data, test_point_dicts):
    """
    Collects the test point ids and inserts them into a field within the dictionary

    param: data this cotains a list of testpoint IDs and their assocaited test_case_id
    param test_point_dict: a dictionary that conatins the test case id and the outcome, the test point id feild is blank at this point

    returns: Fully populated dictionary with Testcase Testpoint and asssociated outcomes
    """
    new_test_point_dicts = {}
    for item in data['value']:
        if item['configuration']['id'] == 1: #1 indictates Test env 10 indicates PreProd env
            test_case_id = item['testCaseReference']['id']
            test_point_id = item['id']
            if str(test_case_id) in test_point_dicts:
                outcome = test_point_dicts[str(test_case_id)]['outcome']
                new_test_point_dicts[str(test_case_id)] = {'outcome': outcome, 'test_point_id': test_point_id}
    return new_test_point_dicts

def fetch_test_points(test_point_dict, header, url):
    """
	Fetches the test points in azure devops
    
    param test_point_dict: a dictionary that conatins the test case id and the outcome, the test point id feild is blank at this point
    param auth: your username and authentication token
    Param plan_id: the plan_id for the test cases you want to access
    Param suite_id: The suite_id for the test case you want to access

    return: Dictionary of testcase testpoint IDS and associated outcome
	"""
    try:
        response = requests.get(url=url, headers=header)
        if response.json() == None:
            return None
        test_points = point_id_collection(response.json(), test_point_dict)
        return test_points
    except HTTPError as http_Err:
        logger.error("Failed to get test points. Status Code: {http_Err}")
    except Exception as err:
        logger.error(f"An error occurred: {err}")
    return None
    
def format_data_for_patch(test_outcomes):
    """
    Takes in the test outcomes and formats them in a way that is readable by an API

    Param test_outcomes: dict that is formatted like Test Case ID: {'test_point_id': 9627, 'outcome': 'Passed'}
    """
    formatted_data = []
    for test_case_id, results in test_outcomes.items():
        test_point_id = results['test_point_id']
        outcome = results['outcome']
        if test_point_id is not None:
            formatted_data.append({
                "id": test_point_id,
                "results": {
                    "outcome": outcome #"Passed" or "Failed"
                }
            })
    return formatted_data

def batch_test_outcome_update(header, data, url):
    """
    Updates the test outcomes in large batches

    Param plan_id: the plan_id for the test cases you want to access
    Param suite_id: The suite_id for the test case you want to access
    Param headers: This assist with data formatting
    param auth: your username and authentication token
    param data: contains formatted data that contains test_point_id, and the outcome of the tests
    """
    try:
        response = requests.patch(url, headers = header, data=json.dumps(data))
    except HTTPError as http_Err:
        logger.error("Failed to get test points. Status Code: {http_Err}")
    except Exception as err:
        logger.error(f"An error occurred: {err}")

def run_test(headers, urls, plan_id, multithreading):
    """
    Runs all the methods and updates azure
    
    Param plan_id: the plan_id for the test cases you want to access
    Param headers: This assist with data formatting, and contains the access code to the service account
    Param multithreading: True or False on whether to intiate multithreading
    """
    current_script_path = Path(__file__).resolve()
    test_results_path = current_script_path.parents[2] / 'test_results.txt'
    test_point_dict = helper.process_test_results(test_results_path)
    suite_ids_queue = fetch_suite_ids(urls, headers, plan_id)
    
    def process_suite(suite_id, test_point_dicts):
        url = urls + f'{plan_id}' + '/Suites/' + f'{suite_id}' + '/TestPoint?api-version=7.2-preview.2'
        test_point_dict_ready_for_input = fetch_test_points(test_point_dict=test_point_dicts, header=headers, url=url)
        formatted_data = format_data_for_patch(test_point_dict_ready_for_input)
        batch_test_outcome_update(header=headers, data=formatted_data, url=url)

    with ThreadPoolExecutor(max_workers=10) as executor:
        if multithreading:
            for suite_id in suite_ids_queue:
                executor.submit(process_suite, suite_id)
        else:
            for suite_id in suite_ids_queue:
                process_suite(suite_id, test_point_dict)
