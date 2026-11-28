// ======================================
// CAREERPATH - MAIN JAVASCRIPT
// ======================================


// 1. STUDENT FORM SUBMISSION AND ML PREDICTION

const studentForm = document.querySelector(".student-form");

if (studentForm) {

    studentForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const getValue = (id) =>
            document.getElementById(id)?.value.trim() || "";

        // Student details
        const student = {
            name: getValue("studentName"),
            studentId: getValue("studentId"),
            cgpa: getValue("cgpa"),
            branch: getValue("branch"),
            skills: getValue("skills"),
            interests: getValue("interests"),
            aptitude: getValue("aptitude"),
            career: getValue("career")
        };

        // Validate student details
        if (Object.values(student).some(value => !value)) {
            alert("Please fill in all student details.");
            return;
        }

        // 24 ML model features
        const modelFeatures = {

            Age: getValue("age"),
            Gender: getValue("gender"),
            Family_Income_Level: getValue("familyIncomeLevel"),
            Location: getValue("location"),
            Interest_Score: getValue("interestScore"),
            Motivation_Level: getValue("motivationLevel"),
            Self_Confidence: getValue("selfConfidence"),
            Stress_Level: getValue("stressLevel"),
            Personality_Type: getValue("personalityType"),
            Decision_Making_Ability: getValue("decisionMakingAbility"),
            Creativity_Index: getValue("creativityIndex"),
            Risk_Tolerance: getValue("riskTolerance"),
            GPA: getValue("cgpa"),
            Math_Score: getValue("mathScore"),
            Programming_Skill: getValue("programmingSkill"),
            Analytical_Skill: getValue("analyticalSkill"),
            Communication_Skill: getValue("communicationSkill"),
            Internship_Count: getValue("internshipCount"),
            Daily_Study_Time: getValue("dailyStudyTime"),
            Online_Course_Usage: getValue("onlineCourseUsage"),
            Device_Usage_Time: getValue("deviceUsageTime"),
            Focus_Duration: getValue("focusDuration"),
            Sleep_Hours: getValue("sleepHours"),
            Activity_Level: getValue("activityLevel")

        };

        // Check all model features
        if (Object.values(modelFeatures).some(value => value === "")) {
            alert("Please complete all 24 assessment fields.");
            return;
        }

        // Convert numeric values
        const numericFeatures = [
            "Age", "Interest_Score", "Motivation_Level",
            "Self_Confidence", "Stress_Level",
            "Decision_Making_Ability", "Creativity_Index",
            "Risk_Tolerance", "GPA", "Math_Score",
            "Programming_Skill", "Analytical_Skill",
            "Communication_Skill", "Internship_Count",
            "Daily_Study_Time", "Online_Course_Usage",
            "Device_Usage_Time", "Focus_Duration",
            "Sleep_Hours", "Activity_Level"
        ];

        numericFeatures.forEach(key => {
            modelFeatures[key] = Number(modelFeatures[key]);
        });

        // Disable button while predicting
        const submitButton = studentForm.querySelector(
            ".submit-button"
        );

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "Generating Prediction...";
        }

        try {

            // Send data to Flask backend
            const response = await fetch("/api/predict", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    student: student,
                    model_features: modelFeatures
                })

            });

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(
                    result.error || "Prediction failed."
                );
            }

            // Save student and prediction results
            sessionStorage.setItem(
                "studentDetails",
                JSON.stringify(student)
            );

            sessionStorage.setItem(
                "predictionResult",
                JSON.stringify(result)
            );

            alert("Career prediction generated successfully!");

            window.location.href = "recommendation.html";

        }

        catch (error) {

            alert("Error: " + error.message);

            console.error("Prediction error:", error);

        }

        finally {

            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = "Submit";
            }

        }

    });

}


// 2. DISPLAY CAREER RESULTS

const savedStudent = sessionStorage.getItem("studentDetails");
const savedPrediction = sessionStorage.getItem("predictionResult");

if (savedStudent) {

    const student = JSON.parse(savedStudent);

    const displayFields = {
        displayName: student.name,
        displayId: student.studentId,
        displayCgpa: student.cgpa,
        displayBranch: student.branch,
        displaySkills: student.skills,
        displayInterests: student.interests,
        displayAptitude: student.aptitude
    };

    Object.entries(displayFields).forEach(([id, value]) => {

        const element = document.getElementById(id);

        if (element) {
            element.textContent = value;
        }

    });

}

if (savedPrediction) {

    const result = JSON.parse(savedPrediction);

    const topCareer = document.getElementById("topCareer");
    const predictionStatus = document.getElementById(
        "predictionStatus"
    );

    if (topCareer) {
        topCareer.textContent = result.recommended_career;
    }

    if (predictionStatus) {
        predictionStatus.textContent =
            "Your career prediction was successfully generated by the Random Forest model.";
    }

}


// 3. DISPLAY SKILL ANALYSIS

if (savedPrediction) {

    const result = JSON.parse(savedPrediction);

    const skillStudentName = document.getElementById(
        "skillStudentName"
    );

    const currentSkills = document.getElementById(
        "currentSkills"
    );

    const skillsToImprove = document.getElementById(
        "skillsToImprove"
    );

    const learningRecommendations = document.getElementById(
        "learningRecommendations"
    );

    if (savedStudent && skillStudentName) {

        const student = JSON.parse(savedStudent);

        skillStudentName.textContent = student.name;

    }

    if (currentSkills && savedStudent) {

        const student = JSON.parse(savedStudent);

        currentSkills.textContent = student.skills;

    }

    if (skillsToImprove) {

        skillsToImprove.textContent = JSON.stringify(
            result.skill_gap_analysis,
            null,
            2
        );

    }

    if (learningRecommendations) {

        learningRecommendations.textContent = JSON.stringify(
            result.learning_recommendations,
            null,
            2
        );

    }

}


// 4. PRINT REPORT BUTTON

const printButton = document.getElementById("printReport");

if (printButton) {

    printButton.addEventListener("click", function () {

        window.print();

    });

}