from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
from crewai_tools import SerperDevTool
from crewai import LLM
from crewai.knowledge.source.json_knowledge_source import JSONKnowledgeSource
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
import os

# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

llm = LLM(
        model="gemini/gemini-2.0-flash",
        temperature=0.5
        )

json_source = JSONKnowledgeSource(
    file_paths=["employee_log.json"]
)

text_source = TextFileKnowledgeSource(
    file_paths=["user_info.txt"]
)

@CrewBase
class DraftEmails():
    """DraftEmails crew"""

    agents_config = 'config/agents_email.yaml'
    tasks_config = 'config/tasks_email.yaml'

    agents: List[BaseAgent]
    tasks: List[Task]

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'], # type: ignore[index]
            verbose=True,
            tools=[SerperDevTool()],
            llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.5,
            )
        )

    @agent
    def email_drafter(self) -> Agent:
        return Agent(
            config=self.agents_config['email_drafter'], # type: ignore[index]
            verbose=True,
            llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.5,
        )
        )
    
    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
        )
    
    @task
    def email_drafting(self) -> Task:
        return Task(
            config=self.tasks_config['email_drafting'], # type: ignore[index]
        )
    
    @crew
    def crew(self) -> Crew:
        """Creates the B2BAgents crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge
        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            memory=False,
            verbose=True,
            manager_llm=llm,
            function_calling_llm=llm,
            knowledge_sources=[text_source, json_source],
            embedder={
                "provider": "google",
                "config": {
                    "model": "models/text-embedding-004",
                    "api_key": os.getenv("GEMINI_API_KEY")
                }
            }
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )

@CrewBase
class B2BAgents():
    """B2BAgents crew"""

    def __init__(self, report_context=None, report_needed=False):
        """
        report_context: list of task names or IDs to use as context in report tasks
        """
        self.report_context = report_context
        self.report_needed = report_needed

    agents_config = 'config/b2bagents.yaml'
    tasks_config = 'config/b2btasks.yaml'


    agents: List[BaseAgent]
    tasks: List[Task]

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'], # type: ignore[index]
            verbose=True,
            tools=[SerperDevTool()],
            llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.5,
            )
        )

    @agent
    def industry_trend_reporter(self) -> Agent:
        return Agent(
            config=self.agents_config['industry_trend_reporter'], # type: ignore[index]
            verbose=True,
            llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.5,
            )
        )
    
    @agent
    def competitor_tracker(self) -> Agent:
        return Agent(
            config=self.agents_config['competitor_tracker'], # type: ignore[index]
            verbose=True,
            llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.5,
            )
        )
    
    @agent
    def reporting_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['reporting_analyst'], # type: ignore[index]
            verbose=True,
            llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.5,
            )
        )
    
    @agent
    def manager(self) -> Agent:
        return Agent(
            config=self.agents_config['manager'], # type: ignore[index]
            verbose=True,
            llm = LLM(
            model="gemini/gemini-2.0-flash",
            temperature=0.5,
            allow_delegation=True
            )
        )


    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'], # type: ignore[index]
        )

    @task
    def reporting_task(self) -> Task:
        return Task(
            config=self.tasks_config['reporting_task'], # type: ignore[index]
            output_file='report.md'
        )
    
    @task
    def industry_trend_reporting_task(self) -> Task:
        return Task(
            config=self.tasks_config['industry_trend_reporting'], # type: ignore[index]
            output_file='report.md'
        )
    
    @task
    def competitor_tracking_task(self) -> Task:
        return Task(
            config=self.tasks_config['competitor_tracking'], # type: ignore[index]
            output_file='report.md',
        )
    
    def get_tasks_for_context(self):
        """Return appropriate tasks based on report_context"""
        tasks = []
        if self.report_context == 1:
            tasks.append(self.research_task())
        elif self.report_context == 3:
            tasks.append(self.industry_trend_reporting_task())
        elif self.report_context == 4:
            tasks.append(self.competitor_tracking_task())
        if self.report_needed:
            tasks.append(self.reporting_task())
        return tasks

    def get_agents_for_context(self):
        """Return appropriate agents based on report_context"""
        agents = []
        if self.report_context == 1:
            agents.append(self.researcher())
        elif self.report_context == 3:
            agents.append(self.industry_trend_reporter())
        elif self.report_context == 4:
            agents.append(self.competitor_tracker())
        if self.report_needed:
            agents.append(self.reporting_analyst())
        return agents

    @crew
    def crew(self) -> Crew:
        """Creates the B2BAgents crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge
        selected_tasks = self.get_tasks_for_context()
        selected_agents = self.get_agents_for_context()
        return Crew(
            agents=selected_agents, # Automatically created by the @agent decorator
            tasks=selected_tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            memory=False,
            verbose=True,
            manager_llm=llm,
            function_calling_llm=llm,
            knowledge_sources=[text_source],
            embedder={
                "provider": "google",
                "config": {
                    "model": "models/text-embedding-004",
                    "api_key": os.getenv("GEMINI_API_KEY")
                }
            }
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
