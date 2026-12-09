from pathlib import Path


# File paths
input_file = Path("example.md")
output_file = Path("index.html")


# Read Markdown file
def read_markdown(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    return content


# Generate HTML document
def generate_html(markdown_content):

    html_content = f"""<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>Markdown Converter</title>

    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            padding: 20px;
            white-space: pre-wrap;
        }}
    </style>

</head>

<body>

{markdown_content}

</body>
</html>
"""

    return html_content


# Save HTML file
def save_html(file_path, html_content):

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(html_content)


# Main program
def main():

    markdown_content = read_markdown(input_file)

    html_content = generate_html(markdown_content)

    save_html(output_file, html_content)

    print("HTML file generated successfully!")
    print(f"Output saved to: {output_file}")


# Run the program
if __name__ == "__main__":
    main()
