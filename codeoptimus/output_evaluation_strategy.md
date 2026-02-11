# Manual Evaluation Report - AI Resume Screening System

## Overview
This report evaluates the performance of our AI-powered resume screening system across multiple test cases using human judgment ratings.

## Evaluation Methodology
Each component is rated on a 1-5 scale:
- **5: Excellent** - Exceeds expectations
- **4: Good** - Meets expectations well
- **3: Satisfactory** - Meets basic expectations
- **2: Below Average** - Some issues present
- **1: Poor** - Significant problems

---

## Test Case 1: Data Analyst Resume vs Data Science JD

### Input Documents
- **Resume:** Anshima Tripathy - Data Analyst (1+ years experience) [A candidate has shared her resume with me for referral]
- **Job Description:** Data Scientist Tesco

### Agent Outputs

#### Parsed Resume Data
```json
{
  "name": "Anshima Tripathi",
  "email": "anshimatripathi2003@gmail.com",
  "phone": "",
  "experience_years": 1,
  "skills": [
    "Machine Learning",
    "Neural Networks", 
    "Supervised & Unsupervised Learning",
    "Scikit-Learn",
    "TensorFlow",
    "Keras",
    "Python",
    "C",
    "JavaScript",
    "MATLAB",
    "Pandas",
    "NumPy",
    "Data Visualization",
    "Matplotlib",
    "Seaborn",
    "Web Development",
    "HTML",
    "CSS",
    "Bootstrap",
    "React",
    "Data Structures & Algorithms",
    "Problem Solving",
    "Jupyter"
  ],
  "education_level": "Bachelor's",
  "education_details": [
    {
      "degree": "Bachelor of Technology",
      "institution": "Banasthali University",
      "year": 2026,
      "gpa": 7.49
    },
    {
      "degree": "Secondary School Certificate",
      "institution": "Sheiling House School",
      "year": 2019,
      "gpa": 87
    },
    {
      "degree": "Higher Secondary School Certificate", 
      "institution": "Sheiling House School",
      "year": 2021,
      "gpa": 87
    }
  ],
  "work_experience": [
    {
      "company": "Tech Mahindra",
      "role": "Data Analyst",
      "duration": "May-June 2024"
    },
    {
      "company": "WE-HACK Hackathon",
      "role": "Runner-Up", 
      "duration": "August 2022"
    },
    {
      "company": "Google WOW Delhi",
      "role": "Participant",
      "duration": "24 March 2023"
    }
  ],
  "certifications": [],
  "summary": "Data Analyst with experience in machine learning, data analysis, and web development. Proficient in Python, JavaScript, and MATLAB. Strong understanding of data structures and algorithms."
}
```

#### JD Match Summary
- **Match Score:** 50%
- **Overall Fit:** Fair
- **Strengths:**
  - Familiarity with data visualization tools and libraries (Matplotlib, Seaborn)
  - Strong in numpy
- **Gaps:**
  - Insufficient experience compared to required 3+ years
  - Missing aws
  - Missing bi

#### Generated Questions

**Technical Questions:**
1. Can you explain how you would implement a neural network using TensorFlow and Keras to solve a supervised learning problem, considering your experience with Python and Scikit-Learn?
2. How would you approach data visualization for a stakeholder report using Matplotlib and Seaborn, and what do you think are the limitations of these tools compared to Tableau or Power BI, which you haven't worked with?

**Behavioral Questions:**
1. With only 1 year of experience, can you tell me about a time when you had to learn a new skill or technology quickly to meet a project deadline, and how you went about doing so?

### Human Evaluation Ratings

```
### 1. Test Case 1 Evaluation (15 pts)

| Component                                          | Rating | Justification                                    |
| -------------------------------------------------- | ------ | -------------------------------------------------|
| Accuracy of Parsed Info                            | 4/5    | Correctly extracted name, email, skills, and     |
|                                                    |        | experience. Missing phone number (empty field)   |
|                                                    |        | and some work experience entries are events      |
|                                                    |        | rather than traditional work roles.              |
| Relevance of JD Match                              | 4/5    | Match score of 50% seems reasonable for junior   |
|                                                    |        | candidate. Correctly identified relevant         |
|                                                    |        | technical skills but could better emphasize      |
|                                                    |        | experience gap impact on overall suitability.    |
| Quality of Interview Questions                     | 4/5    | Questions appropriately target candidate's skill |
|                                                    |        | level and address experience limitations. Good   |
|                                                    |        | mix of technical depth and behavioral assessment |
|                                                    |        | for junior role transition.                      |
| ================================================== | ====== | =================================================|
| Overall Score                                      | 4.0/5  | Strong performance across all evaluation areas   |
```

**Overall Score: 4.0/5**

---

## Test Case 2: Frontend Developer Resume vs Frontend Developer JD (Positive Case)

### Input Documents
- **Resume:** Prashant S – Frontend Developer (3+ years experience) [A Real Employee of MathCo, with an outdated Resume]
- **Job Description:** Frontend Developer - MathCo

### Agent Outputs

#### Parsed Resume Data
```json
{
  "name": "PRASHANT S LAXMESHWARMATH",
  "email": "prashantslxmath@gmail.com", 
  "phone": "+91-7676534465",
  "experience_years": 3,
  "skills": [
    "React.js",
    "JavaScript", 
    "Next.js",
    "HTML",
    "CSS",
    "TailwindCSS",
    "Redux",
    "Redux Toolkit",
    "Express.js",
    "Jest",
    "MongoDB", 
    "Postman",
    "Git",
    "GitHub",
    "VSCode",
    "Jira",
    "Azure DevOps",
    "Windows",
    "macOS"
  ],
  "education_level": "Bachelor's",
  "education_details": [
    {
      "degree": "Bachelor of Computer Applications",
      "institution": "Global College of IT, Management and Commerce, Hubli",
      "year": "2018-2021"
    }
  ],
  "work_experience": [
    {
      "company": "Avo Automation (SLK Software Pvt. Ltd.)",
      "role": "Product Development Engineer - 1",
      "duration": "Dec 2023 – Present"
    },
    {
      "company": "IBO.com (EBO Mart Pvt. Ltd.)",
      "role": "Software Development Engineer - 1", 
      "duration": "Aug 2022 – Dec 2023"
    },
    {
      "company": "Yashas Online Promoters",
      "role": "Web Developer",
      "duration": "Oct 2020 – Oct 2021"
    }
  ],
  "certifications": [
    "Full Stack Web Development Certification - Masai School",
    "AVO Super Squad (Best Project Implementation) Award - AVO Automation"
  ],
  "summary": "MERN / Frontend Developer with 3 years of experience in building websites, proficient in React.js, Next.js, HTML, CSS, JavaScript, TailwindCSS, Redux, Redux Toolkit, and Express.js."
}
```

#### JD Match Summary
- **Match Score:** 50%
- **Overall Fit:** Fair
- **Strengths:**
  - Strong in version control systems (git)
  - Understanding of responsive design principles (implied by experience with TailwindCSS)
  - Experience with modern JavaScript frameworks (React.js)
- **Gaps:**
  - No explicit mention of knowledge of build tools and bundlers (Webpack, Vite)
  - Lack of experience with CSS preprocessors (Sass, Less)

#### Generated Questions

**Technical Questions:**
1. Can you explain how you would implement a feature using a modern JavaScript framework like Next.js, and how you would handle server-side rendering?
2. How do you ensure cross-browser compatibility and accessibility in your frontend applications, and what strategies do you use to test for these factors?

**Behavioral Questions:**
1. How do you collaborate with UX/UI designers to implement their designs, and what strategies do you use to ensure effective communication and feedback?

### Human Evaluation Ratings

```
### 2. Test Case 2 Evaluation (15 pts)

| Component                                          | Rating | Justification                                     |
| -------------------------------------------------- | ------ | ------------------------------------------------- |
| Accuracy of Parsed Info                            | 5/5    | Complete and accurate extraction of all resume   |
|                                                    |        | elements including contact info, skills,         |
|                                                    |        | experience, and certifications.                  |
| Relevance of JD Match                              | 2/5    | Match score of 50% seems too low for a strong    |
|                                                    |        | frontend candidate applying to a frontend role.  |
|                                                    |        | Candidate has excellent React.js, Next.js, and   |
|                                                    |        | modern frontend stack experience - should score  |
|                                                    |        | much higher (75-85%).                            |
| Quality of Interview Questions                     | 4/5    | Technical questions are relevant and appropriate  |
|                                                    |        | for the role. Could include more questions about |
|                                                    |        | specific frameworks mentioned in the resume.     |
| ================================================== | ====== | ================================================= |
| Overall Score                                      | 3.7/5  | Strong parsing but significant scoring issues     |
```

**Overall Score: 3.7/5**

---

## Test Case 3: Frontend Developer Resume vs DevOps Engineer JD (Negative Case)

### Input Documents
- **Resume:** Prashant S – Frontend Developer (3+ years experience) [A Real Employee of MathCo, with an outdated Resume]
- **Job Description:** DevOps Engineer - MathCo

### Agent Outputs

#### Parsed Resume Data
```json
{
  "name": "PRASHANT S LAXMESHWARMATH",
  "email": "prashantslxmath@gmail.com",
  "phone": "+91-7676534465",
  "experience_years": 3,
  "skills": [
    "React.js",
    "JavaScript",
    "Next.js", 
    "HTML",
    "CSS",
    "TailwindCSS",
    "Redux",
    "Redux Toolkit",
    "Express.js",
    "Jest",
    "MongoDB",
    "Postman",
    "Git",
    "GitHub",
    "VSCode",
    "Jira",
    "Azure DevOps",
    "Windows",
    "macOS"
  ],
  "education_level": "Bachelor's",
  "education_details": [
    {
      "degree": "Bachelor of Computer Applications",
      "institution": "Global College of IT, Management and Commerce, Hubli",
      "year": "2018-2021"
    }
  ],
  "work_experience": [
    {
      "company": "Avo Automation (SLK Software Pvt. Ltd.)",
      "role": "Product Development Engineer - 1",
      "duration": "Dec 2023 – Present"
    },
    {
      "company": "IBO.com (EBO Mart Pvt. Ltd.)",
      "role": "Software Development Engineer - 1",
      "duration": "Aug 2022 – Dec 2023"
    },
    {
      "company": "Yashas Online Promoters",
      "role": "Web Developer", 
      "duration": "Oct 2020 – Oct 2021"
    }
  ],
  "certifications": [
    "Full Stack Web Development Certification - Masai School",
    "AVO Super Squad (Best Project Implementation) Award - AVO Automation"
  ],
  "summary": "MERN / Frontend Developer with 3 years of experience in building websites, proficient in React.js, Next.js, HTML, CSS, JavaScript, TailwindCSS, Redux, Redux Toolkit, and Express.js."
}
```

#### JD Match Summary
- **Match Score:** 16%
- **Overall Fit:** Poor
- **Strengths:**
  - Familiarity with Azure DevOps, which is a relevant cloud platform
  - Experience with Git and GitHub, which is useful for version control and collaboration
  - Strong in knowledge of gitops practices
- **Gaps:**
  - No experience with containerization (Docker, Kubernetes)
  - Missing kubernetes
  - Lack of direct experience in DevOps or infrastructure

#### Generated Questions

**Technical Questions:**
1. Can you explain how you have utilized Azure DevOps in your previous roles and how it has helped in streamlining your development and deployment processes?
2. Since you don't have direct experience with containerization tools like Docker or Kubernetes, how would you approach learning and implementing these technologies in a DevOps environment?
3. As you have experience with JavaScript and React.js, how do you think your frontend development skills can be leveraged to improve the monitoring and logging aspects of a DevOps project, especially considering your familiarity with Jest for testing?

**Behavioral Questions:**
1. Describe a challenging technical problem you faced in your previous role. How did you approach solving it, and what was the outcome? What did you learn from this experience, and how has it influenced your approach to problem-solving since then?
2. Can you give an example of a team project you worked on where you had to collaborate closely with developers, QA engineers, and other stakeholders? What was your role, and how did you ensure effective communication and coordination among team members?

### Human Evaluation Ratings

```
### 3. Test Case 3 Evaluation (15 pts)

| Component                                          | Rating | Justification                                     |
| -------------------------------------------------- | ------ | ------------------------------------------------- |
| Accuracy of Parsed Info                            | 5/5    | Complete and accurate extraction of all resume   |
|                                                    |        | elements. Same candidate as previous test case,  |
|                                                    |        | parsing remains consistent.                      |
| Relevance of JD Match                              | 5/5    | Excellent assessment. 16% match score accurately |
|                                                    |        | reflects poor fit between frontend developer and |
|                                                    |        | DevOps role. Correctly identified limited        |
|                                                    |        | transferable skills.                             |
| Quality of Interview Questions                     | 3/5    | Questions acknowledge the skill gap appropriately|
|                                                    |        | but may be too optimistic about role transition. |
|                                                    |        | Could focus more on fundamental DevOps concepts  |
|                                                    |        | to truly assess viability.                       |
| ================================================== | ====== | ================================================= |
| Overall Score                                      | 4.3/5  | Excellent mismatch detection capabilities         |
```

**Overall Score: 4.3/5**

---

## Summary Analysis

### Overall Performance Metrics

```
### 4. System Performance Summary (45 pts total)

| Test Case                                          | Parsed | Match | Questions | Overall |
| -------------------------------------------------- | ------ | ----- | --------- | ------- |
| Data Analyst → Data Scientist                      | 4      | 4     | 4         | 4.0     |
| Frontend → Frontend (Positive)                     | 5      | 2     | 4         | 3.7     |
| Frontend → DevOps (Negative)                       | 5      | 5     | 3         | 4.3     |
| ================================================== | ====== | ===== | ========= | ======= |
| Average Performance                                | 4.7    | 3.7   | 3.7       | 4.0     |
```

### Key Findings

**Strengths:**
- **Excellent Resume Parsing:** Consistently accurate extraction of candidate information across all test cases
- **Good Mismatch Detection:** Effectively identifies poor role fits with appropriate low match scores
- **Relevant Question Generation:** Questions generally align with candidate skills and role requirements

**Areas for Improvement:**
- **Match Score Calibration:** Tendency to underscore good matches (Test Case 2 should have scored 75-85% instead of 50%)
- **Experience Gap Analysis:** Could better weight experience requirements in overall scoring
- **Question Depth:** Some questions could probe deeper into specific technical competencies

**Recommendations:**
1. **Recalibrate Scoring Algorithm:** Adjust weights to better reflect strong skill alignments
2. **Enhanced Experience Weighting:** Factor in experience gaps more significantly in match calculations  
3. **Role-Specific Question Banks:** Develop more targeted technical questions for different roles
4. **Validation Framework:** Implement additional validation checks for match score accuracy

---

## Conclusion

The AI resume screening system demonstrates strong overall performance with an average score of 4.0/5 across diverse candidate profiles and job requirements. The system excels at resume parsing and identifying poor matches but requires calibration improvements for accurately assessing good candidate-role alignments. With targeted improvements to the scoring algorithm and question generation framework, the system shows significant potential for production deployment.