
// ======================================
// CAREERPATH - MAIN JAVASCRIPT
// ======================================


// 1. STUDENT FORM SUBMISSION

const studentForm = document.querySelector(".student-form");

if (studentForm) {
    studentForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const student = {
            name: document.getElementById("studentName").value.trim(),
            studentId: document.getElementById("studentId").value.trim(),
            cgpa: document.getElementById("cgpa").value.trim(),
            branch: document.getElementById("branch").value.trim(),
            skills: document.getElementById("skills").value.trim(),
            interests: document.getElementById("interests").value.trim(),
            aptitude: document.getElementById("aptitude").value.trim(),
            career: document.getElementById("career").value.trim()
        };

        if (
            !student.name ||
            !student.studentId ||
            !student.cgpa ||
            !student.branch ||
            !student.skills ||
            !student.interests ||
            !student.aptitude ||
            !student.career
        ) {
            alert("Please fill in all student details.");
            return;
        }

        sessionStorage.setItem(
            "studentDetails",
            JSON.stringify(student)
        );

        alert("Student details submitted successfully!");

        window.location.href = "recommendation.html";
    });
}


// 2. DISPLAY STUDENT DETAILS ON RECOMMENDATION PAGE

const savedStudent = sessionStorage.getItem("studentDetails");

if (savedStudent) {
    const student = JSON.parse(savedStudent);

    const displayName = document.getElementById("displayName");
    const displayId = document.getElementById("displayId");
    const displayCgpa = document.getElementById("displayCgpa");
    const displayBranch = document.getElementById("displayBranch");
    const displaySkills = document.getElementById("displaySkills");
    const displayInterests = document.getElementById("displayInterests");
    const displayAptitude = document.getElementById("displayAptitude");
    const topCareer = document.getElementById("topCareer");

    if (displayName) displayName.textContent = student.name;
    if (displayId) displayId.textContent = student.studentId;
    if (displayCgpa) displayCgpa.textContent = student.cgpa;
    if (displayBranch) displayBranch.textContent = student.branch;
    if (displaySkills) displaySkills.textContent = student.skills;
    if (displayInterests) displayInterests.textContent = student.interests;
    if (displayAptitude) displayAptitude.textContent = student.aptitude;

    if (topCareer) {
        topCareer.textContent =
            student.career || "Career recommendation pending";
    }
}


// 3. PRINT REPORT BUTTON

const printButton = document.getElementById("printReport");

if (printButton) {
    printButton.addEventListener("click", function () {
        window.print();
    });
}

// 4. DISPLAY STUDENT DETAILS ON SKILLS PAGE

const skillsStudent = sessionStorage.getItem("studentDetails");

if (skillsStudent) {

    const student = JSON.parse(skillsStudent);

    const skillStudentName = document.getElementById("skillStudentName");
    const currentSkills = document.getElementById("currentSkills");

    if (skillStudentName) {
        skillStudentName.textContent = student.name;
    }

    if (currentSkills) {
        currentSkills.textContent = student.skills;
    }
}
