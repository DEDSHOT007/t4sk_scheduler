import heapq
import threading
import time
from collections import defaultdict
import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext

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
        self.all_tasks = []
        self.pending_tasks = []
        self.completed_tasks = []
        self.dependency_graph = defaultdict(set)
        self.dependents = defaultdict(set)
    
    def add_task(self, task):
        if task.task_id in self.tasks:
            return f"Task ID {task.task_id} already exists."
        
        for dep in task.dependencies:
            if dep not in self.tasks:
                return f"Dependency {dep} not found."
        
        self.tasks[task.task_id] = task
        
        for dep in task.dependencies:
            self.dependency_graph[task.task_id].add(dep)
            self.dependents[dep].add(task.task_id)
        
        if not task.dependencies:
            heapq.heappush(self.pending_tasks, task)
        
        return f"Task {task.task_id} added successfully."
    
    def complete_task(self, task_id):
        if task_id not in self.tasks or self.tasks[task_id].completed:
            return f"Invalid or already completed task: {task_id}"
        
        self.tasks[task_id].completed = True
        self.completed_tasks.append(self.tasks[task_id])
        
        for dependent in list(self.dependents[task_id]):
            self.dependency_graph[dependent].remove(task_id)
            if not self.dependency_graph[dependent]:
                heapq.heappush(self.pending_tasks, self.tasks[dependent])
        
        return f"Task {task_id} completed."
    
    def show_pending_tasks(self):
        return [str(task) for task in sorted(self.pending_tasks)]
    
    def show_all_tasks(self):
        if self.tasks:
            self.all_tasks.append(list(self.tasks))
        return [str(task) for task in sorted(self.all_tasks)]
    
    def show_completed_tasks(self):
        return [str(task) for task in self.completed_tasks]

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
                
                current_task = heapq.heappop(self.task_manager.pending_tasks)
                print(f"Executing {current_task}")
                time.sleep(1)
                message = self.task_manager.complete_task(current_task.task_id)
                print(message)

class TaskSchedulerGUI:
    def __init__(self, master):
        self.master = master
        master.title("Smart Task Scheduler")
        
        # Initialize scheduler
        self.scheduler = SmartTaskScheduler()
        
        # Create GUI components
        self.label = tk.Label(master, text="Smart Task Scheduler")
        self.label.pack()

        # Buttons
        tk.Button(master, text="Add Task", command=self.add_task).pack()
        tk.Button(master, text="Show Pending Tasks", command=self.show_pending_tasks).pack()
        tk.Button(master, text="Show All Tasks", command=self.show_all_tasks).pack()
        tk.Button(master, text="Show Completed Tasks", command=self.show_completed_tasks).pack()
        tk.Button(master, text="Start Execution", command=self.start_execution).pack()
        tk.Button(master, text="Exit", command=master.quit).pack()

        # Text area for output
        self.output_area = scrolledtext.ScrolledText(master, width=50, height=15)
        self.output_area.pack()

    def add_task(self):
        try:
            task_id = simpledialog.askstring("Input", "Enter Task ID:")
            user_id = simpledialog.askstring("Input", "Enter User ID:")
            task_name = simpledialog.askstring("Input", "Enter Task Name:")
            priority_level = int(simpledialog.askinteger("Input", "Enter Priority Level (1-Low, 2-Medium, 3-High):"))
            dependencies_input = simpledialog.askstring("Input", "Enter Dependencies (comma-separated Task IDs or leave blank):")
            dependencies = [d.strip() for d in dependencies_input.split(',') if d.strip()] if dependencies_input else []

            task = Task(task_id, user_id, task_name, priority_level, dependencies)
            message = self.scheduler.task_manager.add_task(task)
            messagebox.showinfo("Info", message)
        
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_pending_tasks(self):
        tasks = "\n".join(self.scheduler.task_manager.show_pending_tasks())
        if tasks:
            messagebox.showinfo("Pending Tasks", tasks)
        else:
            messagebox.showinfo("Pending Tasks", "No pending tasks.")

    def show_completed_tasks(self):
        tasks = "\n".join(self.scheduler.task_manager.show_completed_tasks())
        if tasks:
            messagebox.showinfo("Completed Tasks", tasks)
        else:
            messagebox.showinfo("Completed Tasks", "No completed tasks.")

    def show_all_tasks(self):
        tasks = "\n".join(self.scheduler.task_manager.show_all_tasks())
        if tasks:
            messagebox.showinfo("All tasks:",tasks)
        else:
            messagebox.showinfo("All tasks","No tasks")

    def start_execution(self):
        threading.Thread(target=self.scheduler.start_execution).start()

if __name__ == "__main__":
    root = tk.Tk()
    gui_app = TaskSchedulerGUI(root)
    root.mainloop()
