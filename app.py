from flask import Flask, render_template, request, send_file
from bs4 import BeautifulSoup
import requests
import io
import time

def html_to_markdown(element):
    if isinstance(element, str):
        return element
    if element.name in ['strong', 'b']:
        inner = ''.join(html_to_markdown(child) for child in element.children)
        return f'**{inner}**'
    elif element.name == 'a':
        href = element.get('href', '')
        inner = ''.join(html_to_markdown(child) for child in element.children)
        if '#' in href:
            return inner
        else:
            return f'[{inner}]({href})'
    elif element.name == 'br':
        return '\n\n'
    elif element.name in ['em', 'i']:
        inner = ''.join(html_to_markdown(child) for child in element.children)
        return f'*{inner}*'
    else:
        # For other tags or text, recurse
        return ''.join(html_to_markdown(child) for child in element.children)

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    urls = request.form.get('urls', '').splitlines()
    urls = [url.strip() for url in urls if url]
    
    if not urls:
        return "Please enter at least one URL", 400
    
    session = requests.Session()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Connection": "keep-alive"
    }
    session.headers.update(headers)
    
    # Build Markdown content
    markdown_content = []
    for url in urls:
        try:
            response = session.get(url, timeout=10)
            response.raise_for_status()
            time.sleep(1)  # Critical for avoiding rate limits
            
            soup = BeautifulSoup(response.text, 'html.parser')
            main = soup.find('main')

            target_div = main.find('div', {'id': 'import_and_publish_news_modal'})
            if target_div:
                target_div.decompose()

            target_div =main.find('h4',{'class': 'sr-only'}) #Avoid access map title
            if target_div:
                target_div.decompose()
            
            if not main:
                continue
                
            for btn in main.find_all('button', {'data-toggle': 'collapse'}):
                h3 = soup.new_tag('h3')
                h3.string = btn.string
                btn.replace_with(h3)
            
            title = main.find('h1')
            if title:
                markdown_content.append(f"# {title.text}\n")
                export_date = time.strftime("%d %B %Y, %H:%M")
                markdown_content.append(f"Date d'exportation: {export_date}\n\n")
            
            elements = main.find_all(['h2', 'h3', 'h4', 'p', 'li'])
            for elem in elements:
                if elem.name == 'h2':
                    text = elem.get_text(strip=True)
                    markdown_content.append(f"## {text}\n\n")
                elif elem.name == 'h3':
                    text = elem.get_text(strip=True)
                    markdown_content.append(f"### {text}\n\n")
                elif elem.name == 'h4':
                    text = elem.get_text(strip=True)
                    markdown_content.append(f"#### {text}\n\n")
                elif elem.name == 'p':
                    text = html_to_markdown(elem)
                    markdown_content.append(f"{text}\n\n")
                elif elem.name == 'li':
                    text = f"* {html_to_markdown(elem)}"
                    markdown_content.append(f"{text}\n")
            # Add spacer after each non-empty item (except last)
            markdown_content.append("\n\n")

        except Exception as e:
            print(f"Error processing {url}: {str(e)}")
    
    pdf_buffer = io.BytesIO()
    pdf_buffer.write("\n".join(markdown_content).encode('utf-8'))
    pdf_buffer.seek(0)
    
    return send_file(
        pdf_buffer,
        mimetype='text/markdown',
        download_name='output.md',
        as_attachment=True
    )

if __name__ == '__main__':
    app.run(debug=True)
