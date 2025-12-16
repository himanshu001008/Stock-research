from datetime import datetime

# Log file name (project requirement)
LOG_FILE = "system_log.txt"

 
def log_message(message):
    
    with open(LOG_FILE, "a") as f:
        time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{time}] {message}\n")


def notify(func):
    
    def wrapper(*args, **kwargs):
        log_message(f"Started {func.__name__}")
        print(f"Running: {func.__name__}...")
        result = func(*args, **kwargs)
        log_message(f"Finished {func.__name__}")
        return result
    return wrapper
