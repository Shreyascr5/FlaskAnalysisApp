from flask import Flask, render_template, request
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

app = Flask(__name__)

# Ensure plot directory exists
if not os.path.exists('static/plots'):
    os.makedirs('static/plots')

# Dataset will be uploaded by the user
uploaded_df = None


# Helper: save and close plot
def save_plot(fig, name):
    path = f"static/plots/{name}.png"
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    return path


# Home page
@app.route('/', methods=['GET', 'POST'])
def home():
    return render_template('index.html')


# Upload CSV
@app.route('/upload', methods=['POST'])
def upload():
    global uploaded_df
    file = request.files['file']

    if not file.filename.endswith('.csv'):
        return render_template('index.html', message="Please upload a valid CSV file.")

    uploaded_df = pd.read_csv(file)
    return render_template('index.html', message="File uploaded successfully! Now click Generate Analysis.")


# Run full analysis
@app.route('/analyze')
def analyze():
    global uploaded_df

    if uploaded_df is None:
        return render_template('index.html', message="No dataset uploaded yet!")

    df = uploaded_df
    plots = {}

    # 1. Boxplot
    fig = plt.figure()
    df.boxplot(column=["Price", "Rating", "Number_of_Reviews"])
    plots['boxplot'] = save_plot(fig, "boxplot")

    # 2. Histogram
    fig = plt.figure()
    df["Rating"].hist()
    plots['hist'] = save_plot(fig, "hist")

    # 3. Density plot
    fig = plt.figure()
    df["Rating"].plot(kind='density')
    plots['density'] = save_plot(fig, "density")

    # 4. Correlation Heatmap
    fig = plt.figure()
    sns.heatmap(df.corr(numeric_only=True), annot=True, cmap='coolwarm')
    plots['heatmap'] = save_plot(fig, "heatmap")

    # 5. Scatter Plot
    fig = plt.figure()
    plt.scatter(df["Price"], df["Rating"])
    plt.xlabel("Price")
    plt.ylabel("Rating")
    plots['scatter'] = save_plot(fig, "scatter")

    # 6. Hexbin Plot
    fig, ax = plt.subplots()
    df.plot.hexbin(x="Price", y="Rating", gridsize=20, ax=ax)
    plots['hexbin'] = save_plot(fig, "hexbin")

    # 7. Contour Plot
    fig = plt.figure()
    sns.kdeplot(x=df["Price"], y=df["Rating"], fill=True)
    plots['contour'] = save_plot(fig, "contour")

    # 8. Violin Plot
    fig = plt.figure(figsize=(8, 5))
    sns.violinplot(x=df["Platform"], y=df["Rating"])
    plots['violin'] = save_plot(fig, "violin")

    # Summary stats & correlation matrix
    summary = df.describe().to_html(classes='table table-striped')
    corr = df.corr(numeric_only=True).to_html(classes='table table-bordered')

    return render_template("results.html", plots=plots, summary=summary, corr=corr)


# Start Flask server
if __name__ == "__main__":
    app.run(debug=True)
