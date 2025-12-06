# 🇧🇷 minde!! 🇧🇷

# Wazuh Rule Description Analyzer

Python tool for analyzing CSV files exported from **Wazuh**, showing the most frequent rule descriptions (`rule.description`) and their corresponding levels (`rule.level`).

The goal is to make it easier to visualize the most common events, generate quick statistics, and assist NOC/SOC teams in security analysis.

---

## 📌 Features

* Automatic reading of Wazuh CSV files
* Counts the most frequent rule descriptions
* Identifies associated levels
* Displays a user-defined TOP N
* General statistics (total events, unique descriptions, TOP N coverage)
* Optional CSV export of the report
* Interactive terminal interface
* Works on Windows, Linux, and macOS
* No external libraries required (Python standard library only)

---

## 🛠 Requirements

* Python **3.8 or higher**
* A CSV file exported from Wazuh containing:

  * `rule.description`
  * `rule.level`

---

## 🚀 How to Use (Step by Step)

### **1. Clone the repository**

```bash
git clone https://github.com/MatheusFLB/minde.git
cd minde
```

### **2. In the terminal, run the script using your Python environment**

```bash
python minde.py
```

### **3. Select the CSV file**

The program:

* lists all `.csv` files in the current directory
* allows selection by number
* or manual path entry

### **4. Enter how many results you want to see**

Example:

```
How many results do you want to see? (default: 12)
```

### **5. View the report in the terminal**

The report displays:

* ranking position
* frequency
* percentage
* level
* description

### **6. (Optional) Save the result**

You can export the report to a CSV file using an automatically suggested filename.

### **7. (Optional) Analyze another file**

The program will offer this option at the end.

---

## 📄 Example Output

```
#   Freq   %     Level        Description
-----------------------------------------------
1   832    4.5%  5            sshd: authentication failure
2   791    4.3%  multiple     windows: process created
3   655    3.5%  3            web: access denied
```

---