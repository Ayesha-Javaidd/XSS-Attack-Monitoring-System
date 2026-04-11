# XSS Demo Lab - Complete Beginner's Documentation

This document explains everything about your project in plain, easy-to-understand English. We will go through the purpose of the project, how it's structured, and exactly what each file does, so you have a full understanding without needing to know how to code.

---

## 1. Project Overview: What is this?
This project is an **Educational Cybersecurity Lab**. It is designed to demonstrate a common cyber attack called **XSS (Cross-Site Scripting)**. 

### What is XSS?
Imagine a website where users can leave comments. If a hacker leaves a comment that contains malicious, invisible computer instructions instead of normal text, and the website isn't careful, it will save those instructions. Later, when an innocent user opens the page to read comments, their browser secretly runs the hacker's instructions. That is XSS! 

### The "Two Modes" Concept
Your project has a master switch at the top of the interface:
- **Defense Mode OFF (Vulnerable):** In this mode, the website acts carelessly. It takes whatever the user types and displays it blindly. This allows the hacked code to run, showing how the attack happens.
- **Defense Mode ON (Secure):** In this mode, the website cleans up (sanitizes) the user input before showing it, or strictly tells the browser not to run random scripts. The malicious code is deactivated and shown just as plain text.

---

## 2. Project Folder Structure
Your folder contains a few very important files and directories holding different parts of the project:
*   `app.py` - The "Brain" or server logic.
*   `database.db` - The "Memory" where data is saved.
*   `requirements.txt` - The "Ingredient List".
*   `templates/` - The "Blueprints" for your web pages.
*   `static/` - The "Paint" (styling/colors) for your web pages.

Let's look at each one in detail.

---

## 3. The Brain: `app.py`
This is an app built using a Python framework called **Flask**. If your website was a restaurant, Flask is the waiter and `app.py` is the rules the waiter follows to take orders from the internet and serve them web pages.

Here's exactly what `app.py` does:
1. **Starts the Server:** It sets up the actual web server that lets people visit your site locally on port `5000`.
2. **Connects to Memory:** It automatically creates and connects to the database (`database.db`) so it can save user input and logs.
3. **Controls the Toggle:** It listens when you click "Defense Mode ON/OFF" and changes a global setting.
4. **Handles the "Routes" (Web Addresses):** 
    * When someone visits `/` (the home page), it serves the dashboard.
    * When they visit `/stored`, it handles saving their message to the database and showing old messages. If it's a malicious message, it decides whether to run it (vulnerable mode) or clean it (secure mode). 
    * It does the same checks for the `/reflected` and `/dom` paths.
5. **Logs Attacks:** If it spots words like `<script>` or `javascript:` in the input, it shouts "Aha! That's an attack!" and secretly records it into an Attack Log in the database.
6. **Defenses:** In Secure Mode, it implements two powerful defenses:
    * **Sanitization:** It scrubs the text (removes `<script>` tags).
    * **Content Security Policy (CSP):** It sends a strict header to the browser telling it, "Only run scripts that I officially approve."

---

## 4. The Memory: `database.db`
This is a small file created by SQLite. Unlike giant servers, SQLite saves all database tables right inside this `.db` file.
It contains two tables (like Excel sheets):
*   **posts:** Saves the text of the messages people leave on the "Stored XSS" page.
*   **logs:** Saves a record of every attack attempt, when it happened, what they typed, and whether your defense blocked it or failed.

---

## 5. The Ingredients: `requirements.txt`
This tiny text file simply says: "To run this application, I need `Flask`." When you set up the project, you tell Python to read this file and install the necessary libraries. 

---

## 6. The Blueprints: The `templates/` Folder
These are the HTML files. HTML is just a way of structuring text (like headers, paragraphs, and buttons). This project uses "Jinja2" templates, which means they are smart HTML files. They can talk to the brain (`app.py`) to inject data dynamically.

*   `layout.html`: **The Master Template.** Notice how every page has the same dark top-bar, the navigation links, and the big red/green banner showing if Defense is ON or OFF? Instead of copying and pasting that code into every single file, `layout.html` holds it once. All other pages "plugin" to this master layout.
*   `index.html`: **The Dashboard.** The front page that just shows the three big buttons to navigate to the three different XSS lesson pages.
*   `stored.html`: **The Message Board.** This page has a text box and a "Submit" button. Below it, it loops through and displays every past message saved in the database. 
    * *In vulnerable mode*, it uses a special filter called `| safe` which tells the browser "Trust this completely!" (This is what allows the attack to trigger).
    * *In secure mode*, it just treats it safely as plain text text.
*   `reflected.html`: **The Search Page.** It takes whatever you type in the search box, sends it to the server in the URL, and then the server immediately echoes it back onto the page ("You searched for: ..."). Again, if vulnerable, that echoed back text will execute as code.
*   `dom.html`: **The Live Update Page.** Unlike the others, this page doesn't send your text back to `app.py` to be processed. Your web browser handles it directly using Javascript.
    * *In vulnerable mode*, the Javascript uses `.innerHTML` to update the page. This is a notorious command that blindly executes code.
    * *In secure mode*, the Javascript uses `.textContent` or `innerText`, which safely treats the input as meaningless text.
*   `logs.html`: **The Security Dashboard.** It asks `app.py` for all recorded attacks and displays them in a neat table so you can see a history of what attacks were attempted and caught.

---

## 7. The Paint: The `static/` Folder
Any folder named `static` in Flask contains files that don't need to be dynamically processed. This contains images, fonts, and most importantly, `styles.css`.
*   `styles.css` is where all the visual design decisions are made. It turns raw HTML shapes into the beautiful sleek dark mode, colors the buttons, aligns the layout, and makes the UI responsive. When you click "Home" or "Stored XSS", the HTML gets sent to you, and it references this CSS file to know exactly how it should look.

---

## Summary
When you run `python app.py`, the waiter starts waiting. 
1. You visit your local website. The Brain (`app.py`) sees your request.
2. It gathers the right Blueprints from `templates/`.
3. It fetches any necessary data (like old messages) from the Memory (`database.db`).
4. It stitches it all together and sends it to your screen, colored in by `styles.css`.

It's an elegant, complete system meant exactly for teaching how data moves from a user, to the server, and back to the browser—and what goes wrong when that data accidentally consists of computer code instead of human text.
