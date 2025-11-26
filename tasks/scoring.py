from datetime import date

# --- CONFIGURATION WEIGHTS ---
# Adjust these to tune the "Smart Balance" strategy
W_URGENCY = 0.5
W_IMPORTANCE = 0.3
W_EFFORT = 0.2 

def calculate_urgency_score(due_date):
    """
    Calculates score based on due date.
    - Past due: High constant score (1.5)
    - Due soon (<= 7 days): Scales 1.5 -> 0.5
    - Due later (> 7 days): Low score (< 0.5)
    """
    if not due_date:
        return 0.0
        
    today = date.today()
    days_until_due = (due_date - today).days

    if days_until_due <= 0:
        return 1.5  # Overdue or due today
    elif days_until_due <= 7:
        # Linear decay from 1.5 down to 0.5 over 7 days
        return 1.5 - (days_until_due / 7)
    else:
        # Long term tasks get low urgency
        return 0.5 * (1 / (days_until_due - 6))

def calculate_effort_score(estimated_hours):
    """
    Quick Wins: Lower hours = Higher score.
    """
    if estimated_hours <= 0:
        return 0.0
    # Inverse: 1 hour = 0.5, 4 hours = 0.2, etc.
    return 1.0 / (estimated_hours + 1)

def calculate_importance_score(importance):
    """
    Normalize 1-10 scale to 0.1-1.0
    """
    return importance / 10.0

def analyze_tasks(tasks_data):
    """
    Main function to score and sort tasks.
    """
    analyzed_tasks = []
    
    for task in tasks_data:
        # 1. Calculate Factors
        # We use .get() to handle potential missing data safely
        u_score = calculate_urgency_score(task.get('due_date'))
        i_score = calculate_importance_score(task.get('importance', 5))
        e_score = calculate_effort_score(task.get('estimated_hours', 1))
        
        # 2. Dependency Boost
        # Count how many OTHER tasks depend on THIS task
        # (This task is a "blocker" for them)
        task_id = task.get('id')
        dependents_count = 0
        if task_id:
            for other_task in tasks_data:
                if task_id in other_task.get('dependencies', []):
                    dependents_count += 1
        
        dep_boost = dependents_count * 0.2

        # 3. Final Weighted Score
        total_score = (u_score * W_URGENCY) + \
                      (i_score * W_IMPORTANCE) + \
                      (e_score * W_EFFORT) + \
                      dep_boost
                      
        # 4. Attach Results
        task['priority_score'] = round(total_score, 2)
        task['explanation'] = (
            f"Urgency({round(u_score,1)}) + "
            f"Imp({i_score}) + "
            f"Effort({round(e_score,1)}) + "
            f"BlockerBoost({round(dep_boost,1)})"
        )
        
        analyzed_tasks.append(task)
        
    # 5. Sort by Score (Descending)
    analyzed_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
    
    return analyzed_tasks