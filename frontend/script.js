
/* =====================================
   NOTICESYNC - ROLE BASED APPLICATION
===================================== */

let selectedRole = "Student";
let currentUser = "";
let selectedTaskId = null;

let notificationsEnabled = true;

// Role-specific categories
const roleCategories = {
    "Student": ["Assignment", "Class", "Exam", "Society", "Event"],
    "Faculty": ["Class", "Exam", "Society", "Event"],
    "Non-teaching Staff": []
};

// Task data
let tasks = [
    {
        id: 1,
        title: "DSA Assignment",
        description: "Submit the linked list assignment.",
        type: "Assignment",
        date: "2026-12-18",
        time: "10:00",
        priority: "Urgent",
        status: "upcoming"
    },
    {
        id: 2,
        title: "Department Meeting",
        description: "Attend the departmental meeting.",
        type: "Class",
        date: "2026-12-20",
        time: "14:00",
        priority: "Normal",
        status: "upcoming"
    },
    {
        id: 3,
        title: "Python Lab Report",
        description: "Completed laboratory report.",
        type: "Assignment",
        date: "2026-12-12",
        time: "12:00",
        priority: "Normal",
        status: "completed"
    }
];

// Example change records
let changes = [
    {
        id: 101,
        title: "Mathematics Examination",
        type: "Exam",
        description: "Examination venue has been updated.",
        previous: "Room 201",
        updated: "Room 305",
        date: "2026-12-13"
    },
    {
        id: 102,
        title: "Python Assignment",
        type: "Assignment",
        description: "Submission deadline has changed.",
        previous: "18 December",
        updated: "20 December",
        date: "2026-12-13"
    }
];


/* =====================================
   ROLE SELECTION
===================================== */

document.querySelectorAll(".role-btn").forEach(button => {

    button.addEventListener("click", () => {

        document.querySelectorAll(".role-btn").forEach(btn => {
            btn.classList.remove("selected");
        });

        button.classList.add("selected");

        selectedRole = button.dataset.role;

    });

});


/* =====================================
   LOGIN
===================================== */

document.getElementById("login-form").addEventListener("submit", event => {

    event.preventDefault();

    currentUser = document.getElementById("username").value.trim();

    if (!currentUser) return;

    document.getElementById("login-screen").classList.add("hidden");

    document.getElementById("app-screen").classList.remove("hidden");

    document.getElementById("display-name").textContent = currentUser;

    document.getElementById("display-role").textContent = selectedRole;

    document.getElementById("settings-name").textContent = currentUser;

    document.getElementById("settings-role").textContent = selectedRole;

    setupRole();

    renderTasks();

});


/* =====================================
   ROLE CONFIGURATION
===================================== */

function setupRole() {

    const categories = roleCategories[selectedRole];

    // Hide category boxes for non-teaching staff
    const categorySections = [
        "upcoming-categories",
        "completed-categories"
    ];

    categorySections.forEach(id => {

        document.getElementById(id).classList.toggle(
            "hidden",
            categories.length === 0
        );

    });

    // Configure task type dropdown
    const typeSelect = document.getElementById("task-type");

    typeSelect.innerHTML = "";

    if (categories.length === 0) {

        const option = document.createElement("option");

        option.value = "General";
        option.textContent = "General";

        typeSelect.appendChild(option);

    } else {

        categories.forEach(category => {

            const option = document.createElement("option");

            option.value = category;
            option.textContent = category;

            typeSelect.appendChild(option);

        });

    }

}


/* =====================================
   TASK STATUS
===================================== */

function getTaskStatus(task) {

    if (task.status !== "upcoming") {
        return task.status;
    }

    const deadline = new Date(`${task.date}T${task.time}`);

    if (deadline < new Date()) {
        return "missed";
    }

    return "upcoming";

}


/* =====================================
   RENDER ALL TASKS
===================================== */

function renderTasks() {

    const upcoming = tasks.filter(task =>
        getTaskStatus(task) === "upcoming"
    );

    const completed = tasks.filter(task =>
        task.status === "completed"
    );

    const missed = tasks.filter(task =>
        getTaskStatus(task) === "missed"
    );

    renderList("upcoming-list", upcoming);

    renderList("completed-list", completed);

    renderList("missed-list", missed);

    renderChanges();

    document.getElementById("upcoming-count").textContent =
        `(${upcoming.length})`;

    document.getElementById("completed-count").textContent =
        `(${completed.length})`;

    document.getElementById("missed-count").textContent =
        `(${missed.length})`;

    document.getElementById("changes-count").textContent =
        `(${changes.length})`;

    renderCategoryBoxes("upcoming-categories", upcoming, "upcoming");

    renderCategoryBoxes("completed-categories", completed, "completed");

}


/* =====================================
   CATEGORY BOXES
===================================== */

function renderCategoryBoxes(containerId, list, status) {

    const container = document.getElementById(containerId);

    container.innerHTML = "";

    const categories = roleCategories[selectedRole];

    categories.forEach(category => {

        const count = list.filter(task => task.type === category).length;

        const button = document.createElement("button");

        button.className = "category-box";

        button.innerHTML = `
            ${category}
            <span class="category-count">${count} tasks</span>
        `;

        button.addEventListener("click", () => {

            openCategory(category, status);

        });

        container.appendChild(button);

    });

}


/* =====================================
   CATEGORY POPUP
===================================== */

function openCategory(category, status) {

    const filtered = tasks.filter(task =>
        task.type === category &&
        getTaskStatus(task) === status
    );

    document.getElementById("category-title").textContent = category;

    document.getElementById("category-status").textContent =
        status.toUpperCase() + " TASKS";

    renderList("category-task-list", filtered);

    document.getElementById("category-modal").classList.remove("hidden");

}


/* =====================================
   TASK LIST RENDERING
===================================== */

function renderList(elementId, list) {

    const container = document.getElementById(elementId);

    container.innerHTML = "";

    if (list.length === 0) {

        container.innerHTML =
            '<p class="empty-message">Nothing here yet.</p>';

        return;

    }

    list.forEach(task => {

        const item = document.createElement("div");

        item.className = "task-item";

        const left = document.createElement("div");

        const title = document.createElement("h3");

        title.textContent = task.title;

        const description = document.createElement("p");

        description.textContent = task.description;

        left.append(title, description);

        const right = document.createElement("div");

        right.className = "task-meta";

        const priority = document.createElement("span");

        priority.className = `priority ${task.priority.toLowerCase()}`;

        priority.textContent = task.priority.toUpperCase();

        const date = document.createElement("p");

        date.textContent = `${task.date} · ${task.time}`;

        right.append(priority, date);

        item.append(left, right);

        item.addEventListener("click", () => openTask(task.id));

        container.appendChild(item);

    });

}


/* =====================================
   CHANGES LIST
===================================== */

function renderChanges() {

    const container = document.getElementById("changes-list");

    container.innerHTML = "";

    if (changes.length === 0) {

        container.innerHTML =
            '<p class="empty-message">No recent changes.</p>';

        return;

    }

    changes.forEach(change => {

        const item = document.createElement("div");

        item.className = "change-item";

        const title = document.createElement("h3");

        title.textContent = change.title;

        const description = document.createElement("p");

        description.textContent = change.description;

        const category = document.createElement("span");

        category.className = "change-category";

        category.textContent = change.type;

        const date = document.createElement("p");

        date.textContent = `Updated: ${change.date}`;

        item.append(title, description, category, date);

        item.addEventListener("click", () => {

            alert(
                `${change.title}\n\nPrevious: ${change.previous}\nUpdated: ${change.updated}`
            );

        });

        container.appendChild(item);

    });

}


/* =====================================
   TASK DETAILS
===================================== */

function openTask(id) {

    const task = tasks.find(item => item.id === id);

    if (!task) return;

    selectedTaskId = id;

    document.getElementById("detail-title").textContent = task.title;

    document.getElementById("detail-description").textContent =
        task.description;

    document.getElementById("detail-deadline").textContent =
        `Deadline: ${task.date} at ${task.time}`;

    document.getElementById("detail-category").textContent =
        `Type: ${task.type} | Priority: ${task.priority}`;

    document.getElementById("complete-btn").style.display =
        getTaskStatus(task) === "upcoming" ? "block" : "none";

    document.getElementById("details-modal").classList.remove("hidden");

}


/* =====================================
   COMPLETE TASK
===================================== */

document.getElementById("complete-btn").addEventListener("click", () => {

    const task = tasks.find(item => item.id === selectedTaskId);

    if (!task) return;

    task.status = "completed";

    closeModal("details-modal");

    renderTasks();

});


/* =====================================
   UPLOAD NOTICE
===================================== */

document.getElementById("add-btn").addEventListener("click", () => {

    document.getElementById("upload-modal").classList.remove("hidden");

});


/* =====================================
   SAVE NEW TASK
===================================== */

document.getElementById("upload-form").addEventListener("submit", event => {

    event.preventDefault();

    const title = document.getElementById("task-title").value.trim();

    const description =
        document.getElementById("task-description").value.trim();

    const file = document.getElementById("task-file").files[0];

    if (!title) return;

    if (!description && !file) {

        alert("Enter announcement text or upload a file.");

        return;

    }

    if (file && file.size > 10 * 1024 * 1024) {

        alert("File must be smaller than 10 MB.");

        return;

    }

    if (file && !["image/jpeg", "image/png", "application/pdf"].includes(file.type)) {

        alert("Please upload a JPG, PNG or PDF file.");

        return;

    }

    const newTask = {

        id: Date.now(),

        title: title,

        description: description || `Uploaded file: ${file.name}`,

        type: document.getElementById("task-type").value,

        date: document.getElementById("task-date").value,

        time: document.getElementById("task-time").value,

        priority: document.getElementById("task-category").value,

        status: "upcoming"

    };

    if (!newTask.date || !newTask.time) {

        alert("Please select a deadline.");

        return;

    }

    tasks.push(newTask);

    document.getElementById("upload-form").reset();

    closeModal("upload-modal");

    renderTasks();

    alert("Notice added successfully!");

});


/* =====================================
   SETTINGS
===================================== */

document.getElementById("settings-btn").addEventListener("click", () => {

    document.getElementById("settings-modal").classList.remove("hidden");

});


document.getElementById("notification-toggle").addEventListener("change", event => {

    notificationsEnabled = event.target.checked;

});


/* =====================================
   NOTIFICATIONS
===================================== */

document.getElementById("notification-btn").addEventListener("click", () => {

    if (!notificationsEnabled) {

        alert("Notifications are disabled in your settings.");

        return;

    }

    alert(`You have ${changes.length} recent announcement updates.`);

});


/* =====================================
   LOGOUT
===================================== */

document.getElementById("logout-btn").addEventListener("click", () => {

    if (!confirm("Are you sure you want to log out?")) return;

    closeModal("settings-modal");

    document.getElementById("app-screen").classList.add("hidden");

    document.getElementById("login-screen").classList.remove("hidden");

    document.getElementById("login-form").reset();

    currentUser = "";

});


/* =====================================
   DELETE DEMO ACCOUNT
===================================== */

document.getElementById("delete-btn").addEventListener("click", () => {

    if (!confirm("Delete this demo account?")) return;

    tasks = [];

    changes = [];

    closeModal("settings-modal");

    document.getElementById("app-screen").classList.add("hidden");

    document.getElementById("login-screen").classList.remove("hidden");

    document.getElementById("login-form").reset();

    currentUser = "";

});


/* =====================================
   MODAL CONTROLS
===================================== */

function closeModal(id) {

    document.getElementById(id).classList.add("hidden");

}


document.querySelectorAll("[data-close]").forEach(button => {

    button.addEventListener("click", () => {

        closeModal(button.dataset.close);

    });

});


document.querySelectorAll(".modal").forEach(modal => {

    modal.addEventListener("click", event => {

        if (event.target === modal) {

            modal.classList.add("hidden");

        }

    });

});


/* =====================================
   INITIALIZATION
===================================== */

renderTasks();
