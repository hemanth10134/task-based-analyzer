let stagedTasks = [];
let analyzedResults = []; // Store results to allow client-side resorting

// 1. Handle adding tasks to the staging list
document.getElementById('taskForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const task = {
        id: Date.now(), // Temporary ID
        title: document.getElementById('title').value,
        due_date: document.getElementById('dueDate').value || null,
        estimated_hours: parseFloat(document.getElementById('hours').value),
        importance: parseInt(document.getElementById('importance').value),
        dependencies: [] // Simplified for now
    };

    stagedTasks.push(task);
    renderStagingList();
    this.reset(); // Clear form
});

function renderStagingList() {
    const list = document.getElementById('stagingList');
    list.innerHTML = stagedTasks.map(t => 
        `<li>${t.title} <span style="color:#888">(${t.estimated_hours}h, Imp:${t.importance})</span></li>`
    ).join('');
}

// 2. Handle API Call to Analyze Tasks
document.getElementById('analyzeBtn').addEventListener('click', async () => {
    if (stagedTasks.length === 0) {
        alert("Please add some tasks first!");
        return;
    }

    try {
        const response = await fetch('http://127.0.0.1:8000/api/tasks/analyze/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(stagedTasks)
        });

        if (!response.ok) throw new Error('Network response was not ok');
        
        analyzedResults = await response.json();
        
        // Initial render (uses Smart Balance by default because backend sorts it)
        renderResults(analyzedResults);
        
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to analyze tasks. Is the backend server running?');
    }
});

// 3. Handle Sorting Strategies (The Critical Thinking Feature)
document.getElementById('sortStrategy').addEventListener('change', (e) => {
    const strategy = e.target.value;
    let sorted = [...analyzedResults]; // Copy array

    if (strategy === 'smart') {
        // Backend already sent "Smart Balance", sort by priority score descending
        sorted.sort((a, b) => b.priority_score - a.priority_score);
    } else if (strategy === 'fastest') {
        // Sort by Hours (Ascending)
        sorted.sort((a, b) => a.estimated_hours - b.estimated_hours);
    } else if (strategy === 'impact') {
        // Sort by Importance (Descending)
        sorted.sort((a, b) => b.importance - a.importance);
    } else if (strategy === 'deadline') {
        // Sort by Date (Ascending), handling nulls
        sorted.sort((a, b) => {
            if (!a.due_date) return 1;
            if (!b.due_date) return -1;
            return new Date(a.due_date) - new Date(b.due_date);
        });
    }

    renderResults(sorted);
});

// 4. Render the Final Cards
function renderResults(tasks) {
    const container = document.getElementById('resultsList');
    
    container.innerHTML = tasks.map(task => {
        // Determine color class based on priority score
        let priorityClass = 'priority-low';
        if (task.priority_score > 2.0) priorityClass = 'priority-high';
        else if (task.priority_score > 1.0) priorityClass = 'priority-medium';

        return `
            <div class="task-card ${priorityClass}">
                <div class="task-header">
                    <h3>${task.title}</h3>
                    <div class="score-badge">Score: ${task.priority_score}</div>
                </div>
                <div style="margin-top:5px; color:#555">
                    Due: ${task.due_date || 'No Date'} | 
                    Effort: ${task.estimated_hours}h | 
                    Importance: ${task.importance}/10
                </div>
                <div class="explanation">
                    <strong>Why:</strong> ${task.explanation}
                </div>
            </div>
        `;
    }).join('');
}