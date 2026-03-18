document.getElementById("lead-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector("button[type=submit]");
    btn.disabled = true;
    btn.textContent = "Submitting...";

    const data = {
        name: document.getElementById("name").value,
        email: document.getElementById("email").value,
        phone: document.getElementById("phone").value,
        company: document.getElementById("company").value
    };

    try {
        const res = await fetch("/api/leads", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });
        if (res.ok) {
            document.getElementById("lead-form").style.display = "none";
            document.getElementById("success-state").style.display = "block";
        } else {
            throw new Error("Request failed");
        }
    } catch (err) {
        btn.disabled = false;
        btn.textContent = "Book Demo";
        alert("Something went wrong. Please try again.");
    }
});
