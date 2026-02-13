# EPFL URL to MD Converter (bêta)

Unofficial tool for extracting text from a page or news item on the EPFL website and exporting it to markdown format.
Should/could also work on other WordPress-based sites.

Yes, this is a variant of my other script, [epfl to pdf converter](https://github.com/xentenza/url-pdf-converter).

## Install

To run this tool, you'll need Python 3.x and the following libraries:

```bash
pip install flask beautifulsoup4 requests
```

And then...
* Create a directory
* Place the app.py file in your project directory
* Add the index.html into a "templates" directory

## Run Locally
```bash
python3 app.py
```
* Open your web browser and go to http://localhost:5000 (default port)
* Enter one or more URLs (each on a new line) in the form
* Click "Generate" to create a MD

## Usage
* The tool extracts text from the main content area of a webpage (using the main class)
* It supports extracting from EPFL websites and WordPress-based sites
* The output MD will be saved as output.md and automatically downloaded

## Limitations
* for sure a lot of other things, but well.. that's a start
