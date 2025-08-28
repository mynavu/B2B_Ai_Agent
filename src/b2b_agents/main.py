#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from b2b_agents.crew import B2BAgents

from b2b_agents.crew import DraftEmails

import time

import json
from pathlib import Path


warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

file_path = Path(__file__).parent.parent.parent / "knowledge" / "employee_log.json"


def run():
    """
    Run the crew.
    """
    print("Hello John Doe. I am an AI specializing in various companies including yours.")
    time.sleep(1)
    print(f"What do you want to do today?")
    time.sleep(1)
    print(f"1. Search for information about a company\n2. Draft an email from the contact list\n3. Get updates on industry trends\n4. Investigate competitors")
    main_option = input("Enter option: ")
    if main_option == "1":
        company_name = input("What company are you interested in? ")
        print("What do you want to search about?")
        time.sleep(1)
        print(f"1. Overview and recent news\n2. Estimated Revenue & Valuation\n3. Competitor analysis\n4. Employee data\n5. Key People\n6. All the above")
        sub_options = {
                       1:"overview and recent news",
                       2:"estimated revenue & valuation (Annual revenue, total funding, current valuation)", 
                       3:"competitor analysis", 
                       4:"employee data (number of employees, growth percentage of employees)", 
                       5:"key people (Founder, Co-Founder, CEO, CMO, CFO, Founding engineer, CTO, CCO, CPO, CIO, COO)"
                       }
        sub_options[6] = f"{sub_options[1]},{sub_options[2]},{sub_options[3]},{sub_options[4]},{sub_options[5]}"

        sub_option = input("Enter option: ")
        make_report = input("Would you like me to generate a report (y/n)? ")
        report_needed = False
        if make_report != "n":
            report_needed = True
        inputs = {
        'company': company_name,
        'information': sub_options[int(sub_option)],
        'current_year': str(datetime.now().year),
        }
        try:
            B2BAgents(1,report_needed).crew().kickoff(inputs=inputs)
        except Exception as e:
            raise Exception(f"An error occurred while running the crew: {e}")
    elif main_option == "2":
        company_name = input("What company are you interested in? ")
        print(f"Here are the known contact details for {company_name}")
        with open(file_path, "r") as f:
            employee_logs = json.load(f)
        company_index = None
        for i, v in enumerate(employee_logs):
            if v["company"].lower() == company_name.lower():
                company_index = i
                for j,k in enumerate(v["employees"]):
                    print(f"{j}: {k['name']} - {k['role']} - {k['email']}")
        contact_index = int(input("Type the index of the person you want to contact: "))
        contact = employee_logs[company_index]["employees"][contact_index]
        if contact:
            email_type = input("What type of email is this (cold, follow up, etc...)? ")
            inputs = {
            'contact_name': contact["name"],
            'contact_role': contact["role"],
            'contact_email': contact["email"],
            'company': company_name,
            'current_year': str(datetime.now().year),
            'email_type': email_type
            }
            try:
                DraftEmails().crew().kickoff(inputs=inputs)
            except Exception as e:
                raise Exception(f"An error occurred while running the crew: {e}")
        else:
            print("There is no such person in the database.")
    elif main_option == "3" or main_option == "4":
        make_report = input("Would you like me to generate a report (y/n)? ")
        report_needed = False
        if make_report != "n":
            report_needed = True
        inputs = {
        'company': 'N/A',
        'information': 'N/A',
        'current_year': str(datetime.now().year),
        }
        try:
            B2BAgents(int(main_option), report_needed).crew().kickoff(inputs=inputs)
        except Exception as e:
            raise Exception(f"An error occurred while running the crew: {e}")

def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        'current_year': str(datetime.now().year)
    }
    try:
        B2BAgents().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        B2BAgents().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "current_year": str(datetime.now().year)
    }
    
    try:
        B2BAgents().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")
