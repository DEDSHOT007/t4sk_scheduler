import heapq
import time
from collections import deque

class Task:
    def __init__(self, task_id, user_id, task_name, priority_level, dependencies=None):
        self.task_id = task_id
        self.user_id = user_id
        self.task_name = task_name
        self.priority_level = priority_level  # High (1), Medium (2), Low (3)
        self.timestamp = time.time()
        self.dependencies = set(dependencies) if dependencies else set()
        self.completed = False
        self.active = False

    def __lt__(self, other):
        return (self.priority_level, self.timestamp) < (other.priority_level, other.timestamp)

class TaskManager:
    def __init__(self):
        self.task_queue = []  # Min-Heap for priority scheduling
        self.task_map = {}  # Store tasks by ID
        self.completed_tasks = set()  # Track completed task IDs
        self.active_tasks = []  # Track active tasks
        self.dependency_graph = {}  # Track dependencies
    
    def add_task(self, task_id, user_id, task_name, priority_level, dependencies=None):
        if task_id in self.task_map:
            print(f"Error: Task {task_id} already exists.")
            return
        
        new_task = Task(task_id, user_id, task_name, priority_level, dependencies)
        self.task_map[task_id] = new_task
        
        if dependencies:
            for dep in dependencies:
                if dep not in self.task_map:
                    print(f"Error: Dependency task {dep} does not exist.")
                    return
                self.dependency_graph.setdefault(dep, set()).add(task_id)
        
        # Only add the task to the queue if it's not completed
        if task_id not in self.completed_tasks:
            heapq.heappush(self.task_queue, new_task)
        
        print(f"Task {task_id} added successfully.")

    def execute_task(self, task_id):
        task = self.task_map.get(task_id)
        if not task:
            print(f"Task with ID {task_id} does not exist.")
            return
        
        if task.dependencies.issubset(self.completed_tasks):  # Ensure all dependencies are completed
            task.completed = True
            task.active = True
            self.completed_tasks.add(task.task_id)  # Mark task as completed
            self.active_tasks.append(task.task_id)  # Mark task as active
            print(f"Executing Task {task.task_id}: {task.task_name}")
            
            # Resolve dependencies of other tasks that depend on this one
            if task.task_id in self.dependency_graph:
                for dependent in self.dependency_graph[task.task_id]:
                    self.task_map[dependent].dependencies.discard(task.task_id)
                del self.dependency_graph[task.task_id]
            
            # Re-check if any pending tasks can be executed now
            self.recheck_pending_tasks()
        else:
            print(f"Task {task_id} cannot be executed yet, dependencies are not resolved.")

    def show_pending_tasks(self):
        print("Pending Tasks:")
        pending_tasks = []
        for task in sorted(self.task_queue, key=lambda t: (t.priority_level, t.timestamp)):
            if task.task_id not in self.completed_tasks:  # Only show tasks that are not completed
                if task.dependencies.issubset(self.completed_tasks):  # Show tasks whose dependencies are met
                    pending_tasks.append(task)
                    print(f"Task {task.task_id}: {task.task_name} - Priority {task.priority_level}")
        
        if not pending_tasks:
            print("All tasks are completed.")
        
        return pending_tasks

    def recheck_pending_tasks(self):
        # Check all tasks again to see if they can be executed now that some dependencies may have been resolved
        for task in list(self.task_queue):  # Copy to prevent modifying the list while iterating
            if task.dependencies.issubset(self.completed_tasks):
                self.task_queue.remove(task)
                heapq.heappush(self.task_queue, task)

    def show_completed_tasks(self):
        print("Completed Tasks:")
        if not self.completed_tasks:
            print("No tasks have been completed yet.")
        else:
            for task_id in self.completed_tasks:
                task = self.task_map.get(task_id)
                if task:
                    print(f"Task {task.task_id}: {task.task_name} - Priority {task.priority_level}")

    def show_active_tasks(self):
        print("Active Tasks:")
        if not self.active_tasks:
            print("No tasks are currently active.")
        else:
            for task_id in self.active_tasks:
                task = self.task_map.get(task_id)
                if task:
                    print(f"Task {task.task_id}: {task.task_name} - Priority {task.priority_level}")

class SmartTaskScheduler:
    def __init__(self):
        self.task_manager = TaskManager()
    
    def menu(self):
        while True:
            print("\nMenu:")
            print("1. Add Task")
            print("2. Execute Task")
            print("3. Show Pending Tasks")
            print("4. Show Completed Tasks")
            print("5. Show Active Tasks")
            print("6. Exit")
            choice = input("Enter your choice: ")
            
            if choice == '1':
                task_id = int(input("Enter Task ID: "))
                user_id = input("Enter User ID: ")
                task_name = input("Enter Task Name: ")
                priority_level = int(input("Enter Priority Level (1-High, 2-Medium, 3-Low): "))
                dependencies = input("Enter Dependencies (comma-separated task IDs, or leave blank): ")
                dependencies = list(map(int, dependencies.split(','))) if dependencies else []
                self.task_manager.add_task(task_id, user_id, task_name, priority_level, dependencies)
            
            elif choice == '2':
                pending_tasks = self.task_manager.show_pending_tasks()
                if pending_tasks:
                    task_id = int(input("Enter the Task ID to execute: "))
                    self.task_manager.execute_task(task_id)
            
            elif choice == '3':
                self.task_manager.show_pending_tasks()
            
            elif choice == '4':
                self.task_manager.show_completed_tasks()
            
            elif choice == '5':
                self.task_manager.show_active_tasks()
            
            elif choice == '6':
                print("Exiting...")
                break
            
            else:
                print("Invalid choice, please try again.")

if __name__ == "__main__":
    scheduler = SmartTaskScheduler()
    scheduler.menu()
