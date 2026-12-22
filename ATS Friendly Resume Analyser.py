from pyspark.sql import SparkSession
from pyspark import SparkConf
import re
import os
import tkinter as tk
from tkinter import filedialog
import json
import csv
import sys

# -----------------------------
# WINDOWS PYSPARK - NO HADOOP NEEDED
# -----------------------------
print("="*60)
print("Initializing PySpark (Windows - No Hadoop)")
print("="*60)

# Set Python executable
os.environ['PYSPARK_PYTHON'] = sys.executable
os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable

# Disable Hadoop requirements
os.environ['HADOOP_HOME'] = ''
os.environ['HADOOP_CONF_DIR'] = ''

# -----------------------------
# 1. Create Spark Session - Minimal Configuration
# -----------------------------
try:
    spark = SparkSession.builder \
        .appName("BigData Resume Screening") \
        .master("local[1]") \
        .config("spark.driver.host", "127.0.0.1") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .config("spark.ui.enabled", "false") \
        .config("spark.sql.shuffle.partitions", "1") \
        .config("spark.default.parallelism", "1") \
        .config("spark.sql.warehouse.dir", os.path.join(os.getcwd(), "spark-warehouse")) \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")
    
    print(f"✅ Spark Session Created!")
    print(f"✅ Spark Version: {spark.version}")
    print("="*60)
    
except Exception as e:
    print(f"❌ Error creating Spark session: {e}")
    print("\nTrying alternative configuration...")
    
    # Alternative minimal configuration
    spark = SparkSession.builder \
        .appName("Resume Screening") \
        .master("local") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")
    print("✅ Spark Session Created (alternative mode)")
    print("="*60)

# -----------------------------
# 2. Skill List
# -----------------------------
skills_list = [
    "python", "sql", "java", "spark",
    "machine learning", "excel", "tableau",
    "hadoop", "hive", "kafka", "aws",
    "docker", "kubernetes", "mongodb"
]

# -----------------------------
# 3. Clean Text
# -----------------------------
def clean_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# -----------------------------
# 4. Extract Text From File
# -----------------------------
def extract_text_from_file(file_path):
    ext = file_path.split('.')[-1].lower()
    text = ""

    try:
        if ext == "txt":
            with open(file_path, "r", encoding="utf-8", errors='ignore') as f:
                text = f.read()

        elif ext == "csv":
            with open(file_path, "r", encoding="utf-8", errors='ignore') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    text += " ".join(str(v) for v in row.values()) + " "

        elif ext == "json":
            with open(file_path, "r", encoding="utf-8", errors='ignore') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    text = " ".join(str(v) for v in data.values())
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict):
                            text += " ".join(str(v) for v in item.values()) + " "
                        else:
                            text += str(item) + " "
    except Exception as e:
        print(f"⚠ Warning: Could not read {os.path.basename(file_path)}: {e}")

    return text

# -----------------------------
# 5. File Selection with Tkinter
# -----------------------------
root = tk.Tk()
root.withdraw()

print("\n📄 SELECT JOB DESCRIPTION FILE")
job_file_path = filedialog.askopenfilename(
    title="Select Job Description File",
    filetypes=[
        ("Text files", "*.txt"),
        ("CSV files", "*.csv"),
        ("JSON files", "*.json"),
        ("All files", "*.*")
    ]
)

if not job_file_path:
    print("❌ No job description file selected. Exiting.")
    spark.stop()
    sys.exit(0)

print(f"✅ Selected: {os.path.basename(job_file_path)}")

print("\n📁 SELECT RESUME FILES OR FOLDER")
print("   → Select multiple files, OR")
print("   → Cancel and then select a folder")

resume_files = filedialog.askopenfilenames(
    title="Select Resume Files (or Cancel to choose folder)",
    filetypes=[("Supported Files", "*.txt *.csv *.json"), ("All files", "*.*")]
)

resume_paths = []

if resume_files:
    resume_paths = list(resume_files)
    print(f"✅ Selected {len(resume_paths)} resume file(s)")
else:
    print("\n📂 SELECT RESUME FOLDER")
    resume_folder = filedialog.askdirectory(title="Select Resume Folder")
    
    if not resume_folder:
        print("❌ No folder selected. Exiting.")
        spark.stop()
        sys.exit(0)
    
    for file in os.listdir(resume_folder):
        if file.endswith((".txt", ".csv", ".json")):
            resume_paths.append(os.path.join(resume_folder, file))
    
    print(f"✅ Found {len(resume_paths)} resume file(s) in folder")

if not resume_paths:
    print("❌ No resume files found. Exiting.")
    spark.stop()
    sys.exit(0)

# -----------------------------
# 6. Process Job Description
# -----------------------------
print("\n" + "="*60)
print("ANALYZING JOB DESCRIPTION")
print("="*60)

job_text = extract_text_from_file(job_file_path)
job_text_clean = clean_text(job_text)

required_skills = [skill for skill in skills_list if skill in job_text_clean]

print(f"\n📋 Job File: {os.path.basename(job_file_path)}")
print(f"✅ Required Skills Found: {len(required_skills)}")
print(f"   Skills: {', '.join(required_skills)}")
print("="*60)

# -----------------------------
# 7. Process All Resumes
# -----------------------------
print("\n" + "="*60)
print("PROCESSING RESUMES")
print("="*60)

results = []

for idx, path in enumerate(resume_paths, 1):
    file_name = os.path.basename(path)
    print(f"[{idx}/{len(resume_paths)}] Processing: {file_name}")
    
    resume_text = extract_text_from_file(path)
    resume_text_clean = clean_text(resume_text)

    # Find matching skills
    matched_skills = [skill for skill in required_skills if skill in resume_text_clean]

    # Calculate match percentage
    if len(required_skills) > 0:
        match_score = (len(matched_skills) / len(required_skills)) * 100
    else:
        match_score = 0.0

    results.append((file_name, len(matched_skills), float(match_score)))

print(f"\n✅ Processed {len(results)} resume(s)")

# -----------------------------
# 8. Create PySpark DataFrame
# -----------------------------
print("\n" + "="*60)
print("CREATING SPARK DATAFRAME")
print("="*60)

if not results:
    print("❌ No results to display.")
    spark.stop()
    sys.exit(0)

try:
    df = spark.createDataFrame(results, ["Resume", "Matched_Skills", "Match_Percentage"])
    print(f"✅ DataFrame created with {df.count()} records")
    
    # Sort by match percentage (descending)
    df_sorted = df.orderBy(df["Match_Percentage"].desc())
    
except Exception as e:
    print(f"❌ Error creating DataFrame: {e}")
    print("\nFalling back to Python display...")
    
    # Fallback to Python display
    print("\n" + "="*60)
    print("CANDIDATE RANKING (Python Mode)")
    print("="*60)
    
    results_sorted = sorted(results, key=lambda x: x[2], reverse=True)
    
    print(f"\n{'Rank':<6} {'Resume':<35} {'Matched':<10} {'Match %':<10}")
    print("-"*65)
    for idx, (name, matched, percentage) in enumerate(results_sorted, 1):
        print(f"{idx:<6} {name:<35} {matched:<10} {percentage:<10.2f}")
    
    spark.stop()
    print("\n✅ Analysis complete!")
    sys.exit(0)

# -----------------------------
# 9. Display Results
# -----------------------------
print("\n" + "="*60)
print("🏆 CANDIDATE RANKING")
print("="*60)
print()

df_sorted.show(truncate=False)

# -----------------------------
# 10. Additional Statistics
# -----------------------------
print("\n" + "="*60)
print("📊 STATISTICS")
print("="*60)

total_candidates = df_sorted.count()
avg_match = df_sorted.agg({"Match_Percentage": "avg"}).collect()[0][0]
max_match = df_sorted.agg({"Match_Percentage": "max"}).collect()[0][0]
min_match = df_sorted.agg({"Match_Percentage": "min"}).collect()[0][0]

print(f"\nTotal Candidates: {total_candidates}")
print(f"Average Match: {avg_match:.2f}%")
print(f"Best Match: {max_match:.2f}%")
print(f"Lowest Match: {min_match:.2f}%")

# -----------------------------
# 11. Save Results
# -----------------------------
print("\n" + "="*60)
print("💾 SAVING RESULTS")
print("="*60)

# Determine output directory
if resume_files:
    output_dir = os.path.dirname(resume_paths[0]) if resume_paths else os.getcwd()
else:
    output_dir = resume_folder if 'resume_folder' in locals() else os.getcwd()

if not output_dir:
    output_dir = os.getcwd()

output_csv = os.path.join(output_dir, "resume_ranking_results.csv")

try:
    # Convert to Pandas and save as CSV (more reliable)
    pandas_df = df_sorted.toPandas()
    pandas_df.to_csv(output_csv, index=False)
    print(f"✅ Results saved to: {output_csv}")
except Exception as e:
    print(f"⚠ Could not save as CSV: {e}")
    
    # Alternative: Save using Spark (creates a folder)
    try:
        output_folder = os.path.join(output_dir, "resume_ranking_spark")
        df_sorted.coalesce(1).write.mode("overwrite").option("header", "true").csv(output_folder)
        print(f"✅ Results saved to folder: {output_folder}")
    except Exception as e2:
        print(f"⚠ Could not save results: {e2}")

# -----------------------------
# 12. Stop Spark Session
# -----------------------------
print("\n" + "="*60)
spark.stop()
print("✅ Spark session stopped")
print("✅ Analysis complete!")
print("="*60)
