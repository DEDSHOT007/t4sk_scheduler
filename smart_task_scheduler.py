import heapq
import threading
import time
from collections import defaultdict

class Task:
    def __init__(self, task_id, user_id, task_name, priority_level, dependencies=None):
        self.task_id = task_id
        self.user_id = user_id
        self.task_name = task_name
        self.priority_level = priority_level  # Lower number means higher priority
        self.timestamp = time.time()
        self.dependencies = dependencies if dependencies else []
        self.completed = False
    
    def __lt__(self, other):
        return (self.priority_level, -self.timestamp) < (other.priority_level, -other.timestamp)
    
    def __repr__(self):
        return f"Task({self.task_id}, {self.task_name}, Priority: {self.priority_level}, Completed: {self.completed})"

class TaskManager:
    def __init__(self):
        self.tasks = {}
        self.pending_tasks = []
        self.completed_tasks = []
        self.dependency_graph = defaultdict(set)
        self.dependents = defaultdict(set)
    
    def add_task(self, task):
        if task.task_id in self.tasks:
            print(f"Task ID {task.task_id} already exists.")
            return False
        
        for dep in task.dependencies:
            if dep not in self.tasks:
                print(f"Dependency {dep} not found.")
                return False
        
        self.tasks[task.task_id] = task
        
        for dep in task.dependencies:
            self.dependency_graph[task.task_id].add(dep)
            self.dependents[dep].add(task.task_id)
        
        if not task.dependencies:
            heapq.heappush(self.pending_tasks, task)
        
        print(f"Task {task.task_id} added successfully.")
        return True
    
    def complete_task(self, task_id):
        if task_id not in self.tasks or self.tasks[task_id].completed:
            print(f"Invalid or already completed task: {task_id}")
            return False
        
        self.tasks[task_id].completed = True
        self.completed_tasks.append(self.tasks[task_id])
        
        for dependent in list(self.dependents[task_id]):
            self.dependency_graph[dependent].remove(task_id)
            if not self.dependency_graph[dependent]:
                heapq.heappush(self.pending_tasks, self.tasks[dependent])
        
        print(f"Task {task_id} completed.")
        return True
    
    def show_pending_tasks(self):
        print("Pending Tasks:")
        for task in sorted(self.pending_tasks):
            print(task)
    
    def show_completed_tasks(self):
        print("Completed Tasks:")
        for task in self.completed_tasks:
            print(task)

    def show_all_tasks(self):
        for task in self.tasks.values():
            status = "Completed" if task.completed else "Pending"
            print(f"Task ID: {task.task_id}, Name: {task.task_name}, Priority: {task.priority_level}, Status: {status}")

    def filter_tasks(self, filter_type, value):
        filtered_tasks = [task for task in self.tasks.values() if getattr(task, filter_type) == value]
        for task in filtered_tasks:
            print(f"Task ID: {task.task_id}, Name: {task.task_name}, Priority: {task.priority_level}, Status: {'Completed' if task.completed else 'Pending'}")


class SmartTaskScheduler:
    def __init__(self):
        self.task_manager = TaskManager()
        self.lock = threading.Lock()
    
    def start_execution(self):
        thread = threading.Thread(target=self.execute_tasks)
        thread.start()
    
    def execute_tasks(self):
        while True:
            with self.lock:
                if not self.task_manager.pending_tasks:
                    break  # Exit loop if no pending tasks
                
                # Get the highest priority tasks (with equal priority)
                current_task = heapq.heappop(self.task_manager.pending_tasks)
                print(f"Executing {current_task}")
                
                time.sleep(1)  # Simulating execution time
                self.task_manager.complete_task(current_task.task_id)

scheduler = SmartTaskScheduler()

while True:
    print("\nMenu:")
    print("1. Add Task")
    print("2. Show Pending Tasks")
    print("3. Show Completed Tasks")
    print("4. Show All Tasks")
    print("5. Filter Tasks")
    print("6. Start Execution")
    print("7. Exit")
    
    choice = input("Enter your choice: ")
    
    if choice == "1":
        task_id = input("Enter Task ID: ")
        user_id = input("Enter User ID: ")
        task_name = input("Enter Task Name: ")
        priority_level = int(input("Enter Priority Level (1-Low, 2-Medium, 3-High): "))
        
        dependencies_input = input("Enter Dependencies (comma-separated Task IDs or leave blank): ")
        dependencies = [d.strip() for d in dependencies_input.split(',') if d.strip()]
        
        task = Task(task_id, user_id, task_name, priority_level, dependencies)
        
        scheduler.task_manager.add_task(task)
    
    elif choice == "2":
        scheduler.task_manager.show_pending_tasks()
    
    elif choice == "3":
        scheduler.task_manager.show_completed_tasks()
    
    elif choice == "4":
        scheduler.task_manager.show_all_tasks()
    
    elif choice == "5":
        filter_type = input("Filter by (user_id/task_id/task_name/priority): ")
        
        # Ensure valid filter types
        if filter_type not in ['user_id', 'task_id', 'task_name', 'priority']:
            print("Invalid filter type.")
            continue
        
        value = input(f"Enter the value to filter by {filter_type}: ")
        
        scheduler.task_manager.filter_tasks(filter_type, value)
    
    elif choice == "6":
        scheduler.start_execution()
    
    elif choice == "7":
        print("Exited.")
        break
    
    else:
        print("Invalid choice. Please try again.")
