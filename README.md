# ATS Friendly Resume Analyser

A Python and PySpark project that compares resumes with a job description using skill-based text matching. It calculates a match percentage for each resume, ranks candidates, displays summary statistics, and saves the results to a CSV file.

## Features

- Select a job description file using a file picker.
- Select multiple resume files or choose a folder containing resumes.
- Read text from **TXT**, **CSV**, and **JSON** files.
- Clean text by converting it to lowercase and removing non-alphabetic characters.
- Identify required skills from a predefined skill list.
- Find which required skills appear in each resume.
- Calculate a match percentage for every resume.
- Sort and display candidates from highest to lowest match.
- Display summary statistics, including the number of candidates, average match, best match, and lowest match.
- Save the ranked results as `resume_ranking_results.csv`.

## Technologies Used

- **Python** – file handling, text cleaning, and processing.
- **PySpark** – creating and sorting a DataFrame of resume results.
- **Tkinter** – file and folder selection dialogs.
- **CSV and JSON modules** – reading supported input formats.
- **Pandas** – exporting the final results to CSV through the PySpark DataFrame.

## Requirements

- Python installed on your computer.
- Java installed and configured for the PySpark version you use.
- PySpark and Pandas Python packages.

Install the Python packages:

```bash
pip install pyspark pandas
```

> Tkinter is included with many standard Python installations. On some Linux systems, it may need to be installed separately.

## How to Run

1. Clone or download this repository.
2. Open a terminal in the project folder.
3. Install the required Python packages.
4. Run the script:

   ```bash
   python "ATS Friendly Resume Analyser.py"
   ```

5. Select the job description file when prompted.
6. Select multiple resume files, or cancel the file selection and choose a folder containing resumes.
7. View the candidate rankings and summary statistics in the terminal.
8. Find the generated `resume_ranking_results.csv` in the selected resume file's folder (or the selected resume folder).

## Supported Input Formats

| Input | Supported formats |
|---|---|
| Job description | TXT, CSV, JSON |
| Resumes | TXT, CSV, JSON |

## How the Matching Works

1. The script reads the job description and resume files.
2. It cleans the extracted text by converting it to lowercase and removing punctuation, digits, and extra spaces.
3. It checks the job description for skills in a predefined list, such as Python, SQL, Java, Spark, Machine Learning, Excel, Tableau, AWS, and Docker.
4. It checks each resume for the skills identified in the job description.
5. It calculates the match percentage using:

   **Match Percentage = (Number of Matched Skills / Number of Required Skills) × 100**

6. It ranks the resumes in descending order of match percentage.

## Output

The project generates a CSV file named:

`resume_ranking_results.csv`

The output contains these columns:

| Column | Description |
|---|---|
| Resume | Resume file name |
| Matched_Skills | Number of required skills found in the resume |
| Match_Percentage | Percentage of required skills matched |

## Important Notes and Limitations

- The skill list is predefined in the Python script. You can edit `skills_list` to add or remove skills.
- This project uses keyword-based matching. It does not understand the context or meaning of a skill, and it does not use machine learning or a trained ATS model.
- The match percentage represents the proportion of detected required skills found, not a guarantee of a candidate's suitability.
- The script is configured with Windows-oriented PySpark settings. Other operating systems may require configuration changes.
- The script currently supports TXT, CSV, and JSON files; PDF and DOCX resumes are not supported.
- Use sample or anonymised resumes for testing. Do not upload real resumes or other personal information to a public repository.

## Future Improvements

- Add support for PDF and DOCX resumes.
- Improve skill extraction with NLP techniques.
- Add custom skill categories and filtering.
- Create a graphical results dashboard.
- Export additional candidate details and reports.

## Author

**Ruchita Lahu Chavan**

---

If you find this project useful, feel free to star the repository!
