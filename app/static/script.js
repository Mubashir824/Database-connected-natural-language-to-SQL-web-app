// Handle database connection
const dbForm = document.getElementById("dbForm");
const dbMessage = document.getElementById("dbMessage");

dbForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = {
        db_type: document.getElementById("db_type").value,
        db_path: document.getElementById("db_path").value || null,
        user: document.getElementById("user").value || null,
        password: document.getElementById("password").value || null,
        host: document.getElementById("host").value || null,
        port: document.getElementById("port").value ? parseInt(document.getElementById("port").value) : null,
        db_name: document.getElementById("db_name").value || null
    };

    const res = await fetch("/database_connect", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    });
    const result = await res.json();
    dbMessage.textContent = result.message || result.error;
});

// Handle query execution
const queryForm = document.getElementById("queryForm");
const queryResult = document.getElementById("queryResult");

queryForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const question = document.getElementById("question").value;

    const res = await fetch("/use_model", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question })
    });

    const result = await res.json();
    if (result.output) {
        queryResult.textContent = JSON.stringify(result.output, null, 2);
    } else {
        queryResult.textContent = result.error || "Error executing query.";
    }
});
