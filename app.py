# Make sure that the file is located in the same directory as the CSV file("c:\studdata")
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split

# === Function Definitions ===
def generate_labels(data):
    subjects = ['Lan1', 'Lan2', 'Math', 'Science', 'Social']
    def custom_label(row):
        avg = row[subjects].mean()
        failed_count = sum(row[sub] < 50 for sub in subjects)

        if failed_count >= 3:
            return "Need Hard Work"
        elif failed_count >= 1:
            return "Need Focus"
        elif avg > 90:
            return "Excellent"
        elif avg > 70:
            return "Great"
        elif avg >= 50:
            return "Doing Good"
        else:
            return "Need Focus"
    
    data['Status'] = data.apply(custom_label, axis=1)
    return data

# === KNN Model Training ===
def train_knn_model(data):
    subjects = ['Lan1', 'Lan2', 'Math', 'Science', 'Social']
    labeled_data = generate_labels(data.copy())
    X = labeled_data[subjects]
    y = labeled_data['Status']
    knn = KNeighborsClassifier(n_neighbors=3)
    knn.fit(X, y)
    return knn
def predict_student_status(knn_model, marks_list):
    return knn_model.predict([marks_list])[0]


df = None # To store the uploaded DataFrame 

# === Role selection window ===
def show_role_selection():
    clear_window()
    ttk.Label(root, text="Who are you?", style="Custom.TLabel").pack(pady=20)
    ttk.Button(root, text="I'm a Teacher", width=20, command=show_teacher_view).pack(pady=10)
    ttk.Button(root, text="I'm a Student", width=20, command=show_student_login).pack(pady=10)

# === Teacher View ===
def show_teacher_view():
    clear_window()
    ttk.Button(root, text="Upload CSV", command=upload_csv).pack(pady=10)
    global table_frame
    table_frame = ttk.Frame(root)
    table_frame.pack(fill="both", expand=True, padx=10, pady=10)
    ttk.Button(root, text="Show Charts", command=show_charts).pack(pady=5)
    ttk.Button(root, text="Analyze Student Status", command=analyze_student_status).pack(pady=5)
    ttk.Button(root, text="Back to Home", command=show_role_selection).pack(pady=10)
    
def show_charts():
    try:
        student_df = pd.read_csv(r"c:\studdata\last_uploaded.csv")
        subjects = ['Lan1','Lan2','Math', 'Science', 'Social']

        chart_window = tk.Toplevel(root)
        chart_window.title("Select Students to Compare")
        chart_window.geometry("400x500")

        ttk.Label(chart_window, text="Select students:", font=("Arial", 12, "bold")).pack(pady=10)
        
        canvas = tk.Canvas(chart_window, height=250)
        scrollbar = tk.Scrollbar(chart_window, orient="vertical", command=canvas.yview)
        checkbox_frame = ttk.Frame(canvas)

        checkbox_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=checkbox_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=5)
        scrollbar.pack(side="right", fill="y")

        check_vars = []
        names = []

        for _, row in student_df.iterrows():
            name = f"{row['Name']} ({row['RollNo']})"
            var = tk.BooleanVar()
            cb = tk.Checkbutton(checkbox_frame, text=name, variable=var, anchor='w', justify='left')
            cb.pack(fill='x', padx=10, anchor='w')
            check_vars.append(var)
            names.append(name)
        
        def select_all():
            for var in check_vars:
                var.set(True)

        def select_range(start, end):
            for i, var in enumerate(check_vars):
                var.set(start <= i < end)
        
        button_frame = ttk.Frame(chart_window)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Select All", command=select_all).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="1–10", command=lambda: select_range(0, 10)).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="11–20", command=lambda: select_range(10, 20)).grid(row=0, column=2, padx=5)
        ttk.Button(button_frame, text="21–30", command=lambda: select_range(20, 30)).grid(row=0, column=3, padx=5)
        ttk.Button(button_frame, text="31–35", command=lambda: select_range(30, 35)).grid(row=0, column=4, padx=5)

        # Chart Button
        def generate_selected_chart():
            selected_indices = [i for i, var in enumerate(check_vars) if var.get()]
            if not selected_indices:
                messagebox.showwarning("No Selection", "Please select at least one student.")
                return

            plt.figure(figsize=(8, 6))
            for i in selected_indices:
                row = student_df.iloc[i]
                marks = [row.get(sub, 0) for sub in subjects]
                plt.plot(subjects, marks, marker='o', label=names[i])

            plt.title("Selected Student Performance")
            plt.xlabel("Subjects")
            plt.ylabel("Marks")
            plt.ylim(0, 100)
            plt.legend(fontsize="small")
            plt.grid(True)
            plt.tight_layout()
            plt.show()

        ttk.Button(chart_window, text="Generate Chart", command=generate_selected_chart).pack(pady=10)

    except Exception as e:
        messagebox.showerror("Error", f"Could not display chart selection:\n{e}")
def show_subject_difficulty():
    try:
        data = pd.read_csv(r"C:\studdata\last_uploaded.csv")
        subjects = ['Lan1', 'Lan2', 'Math', 'Science', 'Social']
        
        struggling_counts = {sub: (data[sub] < 50).sum() for sub in subjects}
        
        plt.figure(figsize=(6, 4))
        plt.bar(struggling_counts.keys(), struggling_counts.values(), color='orange')
        plt.title("Subject-wise Count of Struggling Students (< 50 marks)")
        plt.ylabel("Number of Students")
        plt.xlabel("Subjects")
        plt.tight_layout()
        plt.show()

        # Collect detailed info
        student_difficulties = []
        for _, row in data.iterrows():
            struggling_subjects = [sub for sub in subjects if row[sub] < 50]
            if struggling_subjects:
                student_difficulties.append({
                    'RollNo': row['RollNo'],
                    'Name': row['Name'],
                    'Struggling_Subjects': ", ".join(struggling_subjects)
                })

        # Show in new window
        detail_window = tk.Toplevel(root)
        detail_window.title("Detailed Struggle Report")
        detail_window.geometry("600x400")

        ttk.Label(detail_window, text="Students Struggling in Subjects", font=("Arial", 12, "bold")).pack(pady=10)

        # Treeview table
        tree = ttk.Treeview(detail_window, columns=('RollNo', 'Name', 'Subjects'), show='headings')
        tree.heading('RollNo', text='Roll No')
        tree.heading('Name', text='Name')
        tree.heading('Subjects', text='Struggling Subjects')
        tree.column('RollNo', anchor='center')
        tree.column('Name', anchor='center')
        tree.column('Subjects', anchor='w')

        for item in student_difficulties:
            tree.insert('', 'end', values=(item['RollNo'], item['Name'], item['Struggling_Subjects']))

        tree.pack(fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(detail_window, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')

    except Exception as e:
        messagebox.showerror("Error", f"Could not generate subject difficulty report:\n{e}")
def analyze_student_status():
    try:
        df = pd.read_csv(r"C:\studdata\last_uploaded.csv")
        df = generate_labels(df)

        subjects = ['Lan1', 'Lan2', 'Math', 'Science', 'Social']
        df['Failed_Subjects'] = df[subjects].apply(lambda row: [sub for sub in subjects if row[sub] < 50], axis=1)
        df['Failed_Count'] = df['Failed_Subjects'].apply(len)

        # ===  Count per status
        status_counts = df['Status'].value_counts()
        plt.figure(figsize=(6, 4))
        status_counts.plot(kind='bar', color='skyblue')
        plt.title("Student Status Distribution")
        plt.ylabel("Number of Students")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

        # === Fail count per subject
        fail_subject_counts = {sub: (df[sub] < 50).sum() for sub in subjects}
        plt.figure(figsize=(6, 4))
        plt.bar(fail_subject_counts.keys(), fail_subject_counts.values(), color='salmon')
        plt.title("Number of Students Failed per Subject")
        plt.ylabel("Fail Count")
        plt.ylim(0, df.shape[0])
        plt.tight_layout()
        plt.show()

        # === Table of failed students
        fail_window = tk.Toplevel(root)
        fail_window.title("Struggling Students Report")
        fail_window.geometry("800x400")

        tree = ttk.Treeview(fail_window)
        tree["columns"] = ("RollNo", "Name", "Status", "Failed_Subjects")
        tree["show"] = "headings"
        for col in tree["columns"]:
            tree.heading(col, text=col)
            tree.column(col, anchor="center")

        for _, row in df.iterrows():
            if row['Failed_Count'] > 0:
                tree.insert("", "end", values=(row["RollNo"], row["Name"], row["Status"], ", ".join(row["Failed_Subjects"])))

        tree.pack(expand=True, fill="both")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def show_student_login():
    clear_window()

    frame = ttk.Frame(root, padding=20)
    frame.pack()

    ttk.Label(frame, text="Enter Roll No:", font=("Helvetica", 12)).grid(row=0, column=0, pady=10)
    roll_entry = ttk.Entry(frame, width=30)
    roll_entry.grid(row=0, column=1, pady=10, padx=10)

    def find_student():
        roll = roll_entry.get().strip()
        try:
            df = pd.read_csv(r"C:\studdata\last_uploaded.csv")

            if 'RollNo' not in df.columns:
                messagebox.showerror("Error", "CSV file missing 'RollNo' column.")
                return

            student_row = df[df['RollNo'].astype(str) == roll]
            if student_row.empty:
                messagebox.showinfo("Not Found", "Roll number not found.")
                return

            student_row = student_row.iloc[0]
            subjects = ['Lan1', 'Lan2', 'Math', 'Science', 'Social']
            marks = [student_row.get(sub, 0) for sub in subjects]
        
            plt.figure(figsize=(7, 5))
            bars = plt.bar(subjects, marks, color=['green' if m >= 50 else 'red' for m in marks])
            plt.ylim(0, 100)
            plt.title(f"{student_row['Name']}'s Marks")
            plt.xlabel("Subjects")
            plt.ylabel("Marks")
            for bar in bars:
                yval = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2.0, yval + 2, f"{int(yval)}", ha='center', va='bottom')
            total = student_row.get("Total", sum(marks))  # fallback if 'Total' column missing
            average = student_row.get("Average", total / len(subjects))  # fallback too
            plt.text(0.95, 0.95, f"Total: {int(total)}\nAvg: {average:.1f}",
                    horizontalalignment='right',
                    verticalalignment='top',
                    transform=plt.gca().transAxes,
                    fontsize=10,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="#d0f0c0", edgecolor="gray"))

            plt.tight_layout()
            plt.show()

        # Train KNN and predict
            knn_model = train_knn_model(df)
            status = predict_student_status(knn_model, marks)
            messagebox.showinfo("ML Prediction", f"Prediction: {status}")

        except Exception as e:
            messagebox.showerror("Error", str(e))


    ttk.Button(root, text="View My Performance", command=find_student).pack(pady=10)
    ttk.Button(root, text="Back to Home", command=show_role_selection).pack(pady=10)

# === CSV Upload & Table ===
def upload_csv():
    global df
    file_path = filedialog.askopenfilename(initialdir=r"c:\studdata", filetypes=[("CSV Files", "*.csv")])
    if file_path:
        try:
            df = pd.read_csv(file_path)
            df = generate_labels(df)
            knn_model = train_knn_model(df)
            subjects = ['Lan1', 'Lan2', 'Math', 'Science', 'Social']
            df['Status'] = df[subjects].apply(lambda row: predict_student_status(knn_model, list(row)), axis=1)
            df.to_csv(r"C:\studdata\last_uploaded.csv", index=False)

            show_table(df)
            messagebox.showinfo("Success", "CSV file loaded and KNN prediction completed.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read or process file:\n{e}")


def show_table(data):
    for widget in table_frame.winfo_children():
        widget.destroy()

    tree = ttk.Treeview(table_frame)
    tree.pack(side='left', fill='both', expand=True)

    tree["columns"] = list(data.columns)
    tree["show"] = "headings"

    for col in data.columns:
        tree.heading(col, text=col)
        tree.column(col, anchor='center')

    for _, row in data.iterrows():
        tree.insert("", "end", values=list(row))

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

def clear_window():
    for widget in root.winfo_children():
        widget.destroy()

root = tk.Tk()
root.title("Student Performance App")
root.geometry("800x500")

show_role_selection()  

root.mainloop()
