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

    def execute_tasks(self):
        executed_tasks = []
        pending_queue = deque()
        
        while self.task_queue:
            task = heapq.heappop(self.task_queue)
            if task.task_id in self.completed_tasks:
                continue  # Skip already completed tasks
            
            if not task.dependencies.issubset(self.completed_tasks):
                pending_queue.append(task)  # Re-add to queue if dependencies are not met
                continue
            
            task.completed = True
            task.active = True
            self.completed_tasks.add(task.task_id)  # Mark task as completed
            self.active_tasks.append(task.task_id)  # Mark task as active
            executed_tasks.append(task.task_id)
            print(f"Executing Task {task.task_id}: {task.task_name}")
            
            if task.task_id in self.dependency_graph:
                for dependent in self.dependency_graph[task.task_id]:
                    self.task_map[dependent].dependencies.discard(task.task_id)
                del self.dependency_graph[task.task_id]
        
        # Re-add the pending tasks that couldn't be executed
        for pending_task in pending_queue:
            heapq.heappush(self.task_queue, pending_task)

        print(f"Completed tasks: {executed_tasks}")
    
    def show_pending_tasks(self):
        print("Pending Tasks:")
        for task in sorted(self.task_queue, key=lambda t: (t.priority_level, t.timestamp)):
            if task.task_id not in self.completed_tasks:  # Only show tasks that are not completed
                print(f"Task {task.task_id}: {task.task_name} - Priority {task.priority_level}")

    def show_completed_tasks(self):
        print("Completed Tasks:")
        for task_id in self.completed_tasks:
            print(f"Task {task_id}")
    
    def show_active_tasks(self):
        print("Active Tasks:")
        for task_id in self.active_tasks:
            print(f"Task {task_id}")

class SmartTaskScheduler:
    def __init__(self):
        self.task_manager = TaskManager()
    
    def menu(self):
        while True:
            print("\nMenu:")
            print("1. Add Task")
            print("2. Execute Tasks")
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
                self.task_manager.execute_tasks()
            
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
