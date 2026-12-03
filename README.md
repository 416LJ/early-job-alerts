# Early Job Alerts: Watch Companies' Careers Pages (Step-by-Step Guide)

This guide shows you how to build a free job alert on your Mac. It watches the **careers pages** of companies you pick. A careers page is the part of a company's own website that lists its open jobs. New jobs show up there **first**, so you can apply early, before many other people.

A few times a day, a small program on your Mac checks those pages. It throws away jobs that do not fit you. Then it sends the best new ones to your iPhone as a reminder.

You do not need to write any code. You copy a few ready-made files, change one settings file, and turn on a timer. It costs **$0**.

![Big picture: the Mac's timer starts the script at set times. The script checks the careers pages of the companies you chose, which come from your settings, from companies.txt and, if you want, from your job applications spreadsheet. Your filters remove jobs that do not fit. A reminder pops up on your iPhone with the top new matches, and every match is also saved on your Mac](images/01-overview.svg)

> **Every company, job title, city, skill and date in this guide is an example.** Change them to fit your own search.

> **Who this is for:** anyone with a Mac who wants to hear about new jobs early. The script's place filter is built for **Canada and the US**. Looking somewhere else? You can still use it. See [Other countries](#other-countries) in Part 3.

---

## Contents

1. [Why careers pages are faster](#why-careers-pages-are-faster)
2. [Words you will see](#words-you-will-see)
3. [What you need](#what-you-need)
4. [Part 1: Copy the template files](#part-1-copy-the-template-files)
5. [Part 2: Choose the companies to watch](#part-2-choose-the-companies-to-watch)
6. [Part 3: Your settings](#part-3-your-settings)
7. [Part 4: Test it](#part-4-test-it)
8. [Part 5: Alerts on your phone](#part-5-alerts-on-your-phone)
9. [Part 6: Turn on the schedule](#part-6-turn-on-the-schedule)
10. [Daily use](#daily-use)
11. [What it cannot see](#what-it-cannot-see)
12. [Troubleshooting](#troubleshooting)
13. [Turn it off or remove it](#turn-it-off-or-remove-it)
14. [Keep your data private](#keep-your-data-private)

---

## Why careers pages are faster

![One job's journey. Day 1: the company posts the job on its own careers page, and the script tells you at its next check. Later, sometimes days later and sometimes never, a copy shows up on big job websites. Later still, many people have applied. Below, how the script does it: 1, you pick companies; 2, it finds each careers page on Greenhouse, Ashby or Lever and tries again in 30 days if it is not found; 3, on the first check, jobs that were already open are recorded but not sent; 4, after that, every new job goes through your filters and the good ones reach your phone. Companies on Workday or their own custom website cannot be watched by the script](images/02-company-sites.svg)

1. **A company posts a new job on its own careers page first.** Big job websites get a copy later, sometimes days later. Some jobs never reach them at all.
2. **So this guide skips the big job websites completely.** It goes straight to the source: the careers pages of the companies you care about.
3. **Many companies use one of three hiring systems that share their job lists openly:** Greenhouse, Ashby and Lever. (A hiring system is the software a company uses to post jobs and collect applications.) The script reads those lists directly. That is free and takes only seconds.
4. **If you hear about a job on day 1, you can apply on day 1.** Early applications are more likely to be read.

---

## Words you will see

### Computer words

| Word | What it means |
|---|---|
| **Terminal** | An app on your Mac where you type commands instead of clicking. To open it, press Command and Space to open Spotlight (the Mac's search box). Type "Terminal" and press Return. |
| **Command** | A line of text you type in Terminal. You run it by pressing Return. |
| **Script** | A small program saved in a file. Ours is called `jobalert.py`. |
| **Python** | A programming language. Our script is written in it. The command for it is `python3`. |
| **Folder path** | The address of a folder, like `$HOME/your-folder-name/logs`. Each `/` goes one folder deeper. |
| **`~` and `$HOME`** | Both mean your home folder. That is the folder named after your Mac user name. Its path is `/Users/` followed by that name. We use `$HOME` inside quotes, because `~` does not work inside quotes. |
| **JSON** | A plain text format for settings. It uses `{ }` and `[ ]` brackets, quotes and commas. Our settings file, `preferences.json`, is written in JSON. |
| **Regex** | Short for "regular expression". A search pattern for text. For example, `(senior\|lead)` matches the word "senior" or the word "lead". |
| **launchd** | The Mac's built-in timer for tasks that run by themselves. It starts programs at set times, even when Terminal is closed. |
| **launchctl** | The Terminal command that talks to launchd. You use it to turn the timer on, off, or check it. |
| **.plist file** | A Mac settings file. The timer's settings are saved in one. |
| **`$ALERTS` and `$ALERTS_SCHEDULE`** | Short names you set up in Part 1. `$ALERTS` stands for the path of your alerts folder. `$ALERTS_SCHEDULE` stands for the name of your schedule. Terminal fills in the real values for you. |
| **CSV** | A simple spreadsheet file. It opens in Numbers or Excel. |
| **.xlsx** | An Excel spreadsheet file. |
| **Markdown (.md)** | Plain text with simple marks, like `#` for a heading. Our results file, `digest.md`, is Markdown. Any text app can open it. |

### Job search words

| Word | What it means |
|---|---|
| **Careers page** | The page on a company's own website that lists its open jobs. |
| **Hiring system** | Software that companies use to post jobs and collect applications. Greenhouse, Ashby, Lever and Workday are examples. Greenhouse, Ashby and Lever share their job lists openly, so the script can read them for free. |
| **Page name** | The short name of a company inside a hiring system. In the web address `jobs.lever.co/acme`, the page name is `acme`. (The script's files call it a "slug".) |
| **Watchlist** | The list of companies the script checks, and where their careers pages are. The script keeps it in `state/companies.json`. |
| **Sweep** | One full run of the script: check, filter, save, and alert. |
| **Fit score** | A number for each job: how many of your skills the job mentions. Higher is better. |

A few more words only matter for the advanced US rules. They are explained [in that section](#advanced-optional-extra-rules-for-us-jobs).

---

## What you need

1. **This project folder** on your Mac. It holds this guide, the `template` folder and the `images` folder. If you got it as a ZIP file, double-click the ZIP to unzip it. Then move the folder somewhere easy to find, like Documents. The project folder can stay in Documents. Only the alerts folder you make in Part 1 must be somewhere else.
2. **A Mac**, signed in to iCloud.
3. **Python 3.** To check, open Terminal and type `python3 --version`, then press Return. If you see a version number, you have it. If a box asks to install "command line developer tools", click **Install**. That gives you Python 3. You can also get it from python.org.
4. **An iPhone** signed in to the **same** Apple Account, with Reminders turned on in iCloud settings. This is only for phone alerts.

That is all. The script only uses parts that come with Python, so you do not install anything else. There are no accounts to make and nothing to pay.

### The steps at a glance

![Eight setup cards in two rows. 1, What you need: a Mac, Python 3 and an iPhone. 2, Part 1: copy the template files into your alerts folder, which can have any name you choose. 3, Part 2: choose the companies to watch. 4, Part 3: set your roles, levels, places and skills. 5, Part 4: test with --dry-run and --test-alert. 6, Part 4: run a first sweep, which records the jobs that are already open. 7, Part 5: learn how alerts reach your phone. 8, Part 6: turn on the timer so the script runs by itself at set times. All eight steps are needed, and everything is free.](images/03-setup-steps.svg)

---

## Part 1: Copy the template files

The `template` folder next to this guide holds four files:

| Template file | What it is |
|---|---|
| `template/jobalert.py` | The script that does each sweep. You do not need to change it. |
| `template/preferences.example.json` | Example settings. You copy it as `preferences.json` and change it. |
| `template/companies.example.txt` | An example company list. You copy it as `companies.txt`. |
| `template/schedule.plist.example` | An example schedule for the Mac's timer. You use it in Part 6. |

### Step 1: Choose your alerts folder and a schedule name

The script needs a folder of its own. This guide calls it your **alerts folder**. You choose its name and where it goes.

1. **Pick a place.** Any folder works, with one rule: it must **not** be inside Desktop, Documents, Downloads or iCloud Drive. macOS does not let programs that run by themselves (like our timer) read those folders. So a scheduled script there would fail. A simple choice is a new folder right inside your home folder.
2. **Pick a folder name.** Any name works, for example `MyJobAlerts`. Letters, numbers, spaces and dashes are fine. Do not use the signs `&`, `|`, `"` or `'`.
3. **Pick a name for the schedule.** This is the name the Mac's timer uses for your job. Use only letters, numbers, dots and dashes, with no spaces. For example: `com.example.jobalert`.
4. Open Terminal.
5. **Check which shell you have.** Terminal runs a program called a **shell**. The shell reads your commands. New Macs use a shell called zsh. Run this (`echo` prints text):

   ```bash
   echo $SHELL
   ```

   If the answer ends in `zsh`, use the lines in the next item as they are. If it ends in `bash`, change `~/.zshrc` to `~/.bash_profile` everywhere in the next item.

6. Save both names, so Terminal remembers them. In the two lines below, change `your-folder-name` and `your-schedule-name` to the names you picked. Then run all three lines:

   ```bash
   echo 'export ALERTS="$HOME/your-folder-name"' >> ~/.zshrc
   echo 'export ALERTS_SCHEDULE="your-schedule-name"' >> ~/.zshrc
   source ~/.zshrc
   ```

   - `~/.zshrc` is a settings file that the shell reads each time you open a Terminal window. These lines add your two names to it.
   - `export` saves a short name that Terminal can use. `>>` adds the line to the end of the file. `source` makes Terminal read the file again right now.
   - From now on, `$ALERTS` means the path of your alerts folder, and `$ALERTS_SCHEDULE` means your schedule name. Every command in this guide uses them, so you can copy the commands exactly as they are.
   - Want the folder somewhere else? Put its full path after `$HOME/`. For example, `$HOME/Projects/your-folder-name` puts it inside a folder called Projects.

7. Check that it worked:

   ```bash
   echo "$ALERTS" "$ALERTS_SCHEDULE"
   ```

   It should print your folder path and your schedule name. If it prints an empty line, run `source ~/.zshrc` (or `source ~/.bash_profile`) and try again.

### Step 2: Copy the files into your alerts folder

1. Go to the project folder (the folder with this guide). Type `cd` and a space. Drag the project folder from Finder into the Terminal window. Then press Return. (`cd` means "change directory". It moves you into a folder.)
2. Make your alerts folder, with its `logs` and `state` folders inside. `mkdir -p` makes folders:

   ```bash
   mkdir -p "$ALERTS/logs" "$ALERTS/state"
   ```

3. Copy the script. `cp` copies a file:

   ```bash
   cp template/jobalert.py "$ALERTS/"
   ```

4. Copy the example settings and the example company list, and give them their real names. The `-n` part means "never replace a file that is already there", so your own files are safe if you run this again:

   ```bash
   cp -n template/preferences.example.json "$ALERTS/preferences.json"
   cp -n template/companies.example.txt "$ALERTS/companies.txt"
   ```

5. To open your alerts folder in Finder any time, run:

   ```bash
   open "$ALERTS"
   ```

The script always works in the folder it is in. It reads its settings from there and saves its results there.

![Folder map: your project folder holds the template folder. You copy the templates into your alerts folder, which can have any name, but not inside Desktop, Documents, Downloads or iCloud Drive. That folder holds jobalert.py, preferences.json and companies.txt, which you edit, and digest.md, jobs.csv, state/companies.json, state/seen.json and logs, which the script makes. The schedule file goes in the LaunchAgents folder, the standard place for timer files on every Mac, named after your schedule. Your optional job applications spreadsheet stays wherever you keep it](images/04-folders.svg)

After your first sweep, your alerts folder will hold these files:

| File | Who makes it | What it is |
|---|---|---|
| `jobalert.py` | You copy it | The script that does each sweep |
| `preferences.json` | You copy and edit it | Your settings |
| `companies.txt` | You copy and edit it | Optional. Companies to watch, one per line |
| `digest.md` | The script | A section for every sweep that finds matches, newest at the top, with links to the matches. Sweeps with 0 matches are only written in the log. Inside each section, the best fit comes first. |
| `jobs.csv` | The script | Every match ever found. Opens in Numbers or Excel. |
| `state/companies.json` | The script | The watchlist: each company and its careers page |
| `state/seen.json` | The script | Jobs already checked, so you never get the same job twice |
| `logs/` | The script | Diaries of what happened on each run |

---

## Part 2: Choose the companies to watch

This is the most important part. The script can only tell you about jobs at companies you give it.

### Where the company list comes from

The script collects company names from up to three places. You can use one, two or all three.

1. **The `watch_companies` list** in `preferences.json`.
2. **The file `companies.txt`** in your alerts folder. One company name per line. Lines that start with `#` are notes, and the script skips them.
3. **Your job applications spreadsheet** (optional). If you keep one, the script can watch every company in it. See [Skip jobs you already applied to](#optional-skip-jobs-you-already-applied-to).

You only type the company **name**, for example `Example Robotics`. The script finds the careers page by itself.

### Step 3: Pick good companies

1. **Pick companies you would really like to work for.** 20 to 100 is a good start. More is fine, because checks are fast.
2. **Check which hiring system each one uses.** Only companies on Greenhouse, Ashby or Lever can be watched. Here is how to check:
   1. Open the company's careers page in your web browser.
   2. Click any job.
   3. Look at the web address at the top of the browser.

| The web address has | Hiring system | Can the script watch it? |
|---|---|---|
| `greenhouse.io`, or `gh_jid=` at the end | Greenhouse | Yes |
| `jobs.ashbyhq.com` | Ashby | Yes |
| `jobs.lever.co` | Lever | Yes |
| `myworkdayjobs.com` | Workday | No. See [What it cannot see](#what-it-cannot-see). |
| Anything else | Another system, or the company's own site | No |

Many young tech companies use Greenhouse, Ashby or Lever. Banks and very big companies often use Workday.

### Step 4: Write your list

**Option A: use `companies.txt` (easiest).**

1. Open it in TextEdit. `open -e` opens a file in TextEdit:

   ```bash
   open -e "$ALERTS/companies.txt"
   ```

2. **Delete the two example names** (`Example Company One` and `Example Company Two`).
3. Type one company name per line. For example (made-up names):

   ```text
   # Robotics companies
   Example Robotics
   Sample Health Labs
   # Check by hand, uses Workday: Example Bank
   ```

4. Save the file.

**Option B: use `watch_companies` in `preferences.json`.** If this is new to you, use Option A instead. You can do Option B later, in Part 3.

1. First do [Step 5](#step-5-open-your-settings-file). It makes a backup and stops TextEdit from breaking the quotes.
2. Find `"watch_companies"`. Replace the two example names with your own. Each name goes in quotes, with a comma between names and no comma after the last one:

   ```json
   "watch_companies": [
     "Example Robotics",
     "Sample Health Labs"
   ],
   ```

   If you only use `companies.txt`, make this list empty: `"watch_companies": [],`

3. Save the file. Then run the JSON check in [Step 8](#step-8-check-that-your-settings-file-is-still-valid-json).

**Either way, delete the example names.** If you leave them, the script will look for those made-up companies and never find them.

### How the script finds each careers page

1. It turns the company name into a few likely page names. It drops words like Inc, Corp or Ltd, then joins the rest. For example, "Example Robotics Inc" gives `examplerobotics`, `example-robotics` and `example`.
2. It tries those page names on Greenhouse, Ashby and Lever. On Greenhouse, it also checks that the page's own company name matches. The short name (`example`) is only tried on Greenhouse, because of that check.
3. **Found:** the company joins the watchlist in `state/companies.json`, with its hiring system and page name.
4. **Not found:** it tries again after 30 days. A company with no open jobs right now may not be found yet. A company on Workday or its own site is never found.
5. **No answer** (for example, your Mac has no internet yet): this does not count as "not found". The log says "Could not reach the careers sites", and the next sweep tries again.

This happens during a sweep. Each sweep looks up at most 300 new company names. It checks 8 at the same time, to be fast.

### What happens on the first check

The first time the script checks a company's careers page:

1. **Jobs that were already open are recorded, but you are not alerted about them.** (Jobs dated yesterday or today still count as new. Jobs with no date are recorded as already open.)
2. **From the next sweep on, any job the script has not seen before is new.** New jobs go through your filters, and the good ones reach your phone.

So you only hear about jobs posted **after** you start watching. That keeps your alerts short and fresh. If you want to see the jobs that were already open, visit the company's careers page yourself.

---

## Part 3: Your settings

All your settings live in `preferences.json`. Every part has a short note (names that start with `_`, like `_about`) that explains it. The script skips those notes.

### How one sweep filters jobs

![A funnel of 10 steps: check every watched careers page, 8 at a time; skip jobs already seen; drop titles with the wrong level; keep titles with your role words; keep your places; optional, skip jobs posted before your start date; drop jobs asking for more years than your limit; optional, run the US rules; optional, skip jobs you already applied to; then score the fit, save and alert](images/05-filter-funnel.svg)

1. **Check.** Every careers page on the watchlist is checked, 8 at a time. This usually takes seconds.
2. **Skip old jobs.** Any job seen in an earlier sweep is skipped.
3. **Drop the wrong level.** Titles with words you do not want (for example senior, lead or manager) are removed.
4. **Keep your kind of job.** Only titles with your role words (for example nurse, analyst or coordinator) stay.
5. **Keep your places.** Jobs outside your chosen cities and areas are removed.
6. **Optional: keep only recent jobs.** If you set a start date, older jobs are removed.
7. **Drop jobs asking for too much experience.** The script reads the job description. If a job asks for more years than your limit, it is removed.
8. **Optional: extra rules for US jobs.** Only if you turn them on. Most readers can skip them.
9. **Optional: skip jobs you already applied to.** Only if you connect your spreadsheet.
10. **Score, save and alert.** Each job gets a fit score. Matches are saved in `digest.md` and `jobs.csv`. You get a Mac notification and a reminder on your iPhone with the top matches.

### Step 5: Open your settings file

1. Make a backup copy first, so you can undo mistakes:

   ```bash
   cp "$ALERTS/preferences.json" "$ALERTS/preferences.backup.json"
   ```

2. Open it in TextEdit:

   ```bash
   open -e "$ALERTS/preferences.json"
   ```

3. If TextEdit changes your straight quotes `"` into curly quotes, the file breaks. To stop that: click the **Edit** menu, then **Substitutions**, and untick **Smart Quotes**. To turn it off for good: click the **TextEdit** menu, then **Settings**, and untick **Smart quotes**.

### Step 6: Change the main settings

Some settings sit inside a bigger block. The table names the block in brackets.

| To change | Edit this part | Example value in the template |
|---|---|---|
| Words a job title must have | `role_title_regex` | nurse, nursing, analyst, coordinator, assistant |
| Title words to skip | `exclude_title_regex` (inside `seniority`) | senior, lead, manager, and more (internships are kept) |
| Most years of experience allowed | `max_required_years` (inside `seniority`) | 3 |
| Places you want jobs in | `locations` | Winnipeg (Canada) and Denver (US) |
| Skills used for the fit score | `skills_for_fit_score` | excel, scheduling, customer service, patient care |
| Companies to watch | `watch_companies` | two example names to replace |
| How you get alerts | `notify` | a Reminders list (pick any name) |

Tips for each part:

1. **Roles (`role_title_regex`).** A job title must contain at least one of these words to be kept. If you want "Data Analyst" jobs but "analyst" is not in this list, those jobs are thrown away. So check that your kind of job is covered.
2. **Levels (`exclude_title_regex`).** A title with one of these words is dropped. Remove a word if you want to see those jobs. For example, remove `lead` if you are open to lead roles. The example list keeps internships. Do not want them? Add `|intern|internship|co-?op|student` just before the last `)` sign.
3. **Years (`max_required_years`).** If a job says it needs more years of experience than this number, it is dropped.
4. **Skills (`skills_for_fit_score`).** Write them in lower case. The more of them a job mentions, the higher it appears in your alert.
5. **Places (`locations`).** See "Adding a place" below.

**About regex.** `role_title_regex` and `exclude_title_regex` are regex patterns. The `|` sign means "or". So `(nurse|caregiver)` keeps titles with "nurse" or "caregiver". Be careful: one wrong character can break the filter. Inside this file, every backslash is written twice. For example, `\\b` means "the edge of a word". Keep the double backslashes.

**Adding a place.** Places go in two lists: `canada` and `usa`. Each place has a `match` list: words in lower case. A job is kept only if its location contains one of them, for example `"winnipeg"` or `"steinbach"`.

To add a place:

1. Copy one place block, from `{` to the matching `}`.
2. Click right after the `}` of the last block in that list.
3. Type a comma.
4. Paste.
5. Change the `match` words (and the `_about` note, if you like).

To stop using a place, delete its block. You can delete the whole `canada` or `usa` list if you only want one country.

**Pick match words with care.** A job's location is checked against the `match` words of all your places. Canadian places are checked first. A short name can match a different place with the same name. For example, "halifax" also matches Halifax in England. Use longer words like `"halifax, ns"` where you can. That is why the template uses `"aurora, co"`: many places are called Aurora.

**Remote jobs.** A job whose location says both "Remote" and "Canada" counts as a Canada job, even if you did not add a remote place. To keep other remote jobs, add the word `"remote"` to the `match` list of a place. Be careful: this keeps remote jobs from **any** country, and they count as that place's country.

### Other countries

The script only knows two lists, `canada` and `usa`. But the `match` words can be any words. So you can still watch places in other countries:

1. Put your places in the `canada` list. For example, a reader in Ireland could use `"match": ["dublin", "cork"]`.
2. The script keeps those jobs. The only odd part: the alert counts them as "CA" (Canada).
3. Delete the `usa` list if you do not want US jobs.
4. Want the right country name in your alerts? That needs a small change to `jobalert.py`: a third list of places (for example `ireland`) that the alert counts as its own country (for example `IE`).

### Step 7: Check your alert settings

In the `notify` block:

1. `reminders_list` is the name of the Reminders list for alerts. Pick any name you like. The template uses `"Job Alerts"` as an example. Set it to `""` to turn phone alerts off. (With `""`, the test alert in Part 4 sends nothing. It only writes a note in the log.)
2. `macos_notification`: `true` shows a pop-up on your Mac. `false` turns it off.
3. `alert_top_n` is how many top jobs each reminder lists (5 in the template).

### Optional: only show jobs posted from a certain date

If you only want brand new jobs, you can tell the script to ignore anything older.

1. In `preferences.json`, find `"posted_since": ""`.
2. Put a date in the form year, month, day. For example: `"posted_since": "2026-12-01"`.
3. From now on, jobs posted before that date are skipped. Jobs that show no posting date are skipped too, so nothing old slips in.
4. To turn this off, set it back to `""`.

### Optional: skip jobs you already applied to

If you keep a spreadsheet of your job applications, the script can read it. It leaves out jobs you already applied to.

1. Your spreadsheet must be an Excel file (`.xlsx`). If you use Numbers or Google Sheets, export a copy as `.xlsx`.
2. One row must hold the column names. It can be any row, not only the first. One column must be named exactly **Company**. Without it, the script cannot read your sheet.
3. Four more columns are optional: **Role**, **Job Posting URL**, **Application Date** and **Status**. The script uses them only if they are spelled exactly like that. If your columns have other names, rename them to match. Otherwise the script quietly ignores them.
4. In `preferences.json`, find the `applied_tracker` block and fill in:
   - `"path"`: where the file is. Example: `"~/My Applications.xlsx"`.
   - `"sheet"`: the name of the tab with your applications. The template's example is `"Applications"`. Change it to your tab's name. It must match exactly.
5. **Close the file in Excel** before a sweep runs. The script cannot read it while Excel has it open.
6. What happens next:
   - A job is **skipped** if its link matches a link in your sheet, or if the company and role both match.
   - A new role at a company you applied to before is **kept with a note**, for example: "you applied to Example Co before (2 role(s), last 2026-11-10, Rejected)".
7. The script reads the sheet fresh on every sweep, so new rows count right away. Save the file and the next sweep sees your changes.
8. **Where to keep the file.** The timer may not be allowed to read the Desktop, Documents or Downloads folders. Does the log say "Could not read the applied-jobs tracker"? Move the file, or a copy, to your home folder or your alerts folder. Then change `"path"` to the new place.

**Watch every company in your spreadsheet.** Set `"watch_tracker_companies": true`. Now every company in the **Company** column joins your company list. Companies on Workday or their own site are simply not found, and that is fine. This needs a `"path"` above.

### Advanced (optional): extra rules for US jobs

**Most readers can skip this section.** It is only for people with special limits on which US jobs they can take.

The template has two **optional example** blocks that only check US jobs. They read the full job description. **Both are off.** Their names start with `OFF_`. To turn one on, remove `OFF_` from its name. For example, change `"OFF_tn_screening"` to `"tn_screening"`.

![Advanced, optional flow chart for US jobs. If the restricted_work patterns match, for example security clearance, ITAR, EAR or U.S. person, the job is dropped. If a visa drop pattern in tn_screening matches, for example US citizens only or green card holders only, it is dropped. If it welcomes visa holders, it is kept and tagged TN-friendly. If it only says no visa sponsorship, it is kept and tagged check sponsorship. Otherwise it is kept with no blockers](images/06-us-job-check.svg)

Words used in this section:

| Word | What it means |
|---|---|
| **Visa sponsorship** | When a company helps you get permission to work in its country. |
| **TN** | One kind of US work visa. The script's tags use these letters for its visa check. |
| **Security clearance** | Government permission to see secret information. |
| **ITAR and EAR** | US export laws. They limit who can see some military or technical information. Job posts often say "U.S. person" when these laws apply. |

1. **`restricted_work`** (in the template: `OFF_restricted_work`): use it if you cannot take US jobs that need a security clearance. It also catches jobs under US export laws (ITAR or EAR).
   - `exclude_regex`: a job is dropped if its title, company or description matches.
   - `caution_regex`: the job is kept, with a note to read it closely (for example, it mentions defence work).
2. **`tn_screening`** (in the template: `OFF_tn_screening`): an example work visa check. Change the patterns to fit your own visa. The script needs this exact block name.
   - `exclude_regex`: dropped. For example, it says "US citizens only" or "green card holders only".
   - `green_regex`: kept and tagged **[TN-friendly]** in the alert (for example it mentions sponsorship or relocation help). A match does not count if the words just before it say "no" or "not", so "no visa sponsorship is available" is not tagged TN-friendly.
   - `caution_regex`: kept and tagged **[TN: check sponsorship]** (for example it only says "no visa sponsorship"). Ask the recruiter.
   - `risky_title_regex`: adds a note (it does not drop the job). It shows for titles like Developer, Programmer, Web or Front-end, unless the title also says Engineer. Some work visas only cover certain job titles. Delete this line if you do not need it.
3. The tags and the `TN` column in `digest.md` use the letters "TN" because they are built into the script. Read them as "visa-friendly" and "check the visa wording".
4. A US job with no description is kept, with a note to check it yourself. This note shows even if both blocks are off.

Editing tips:

1. To turn off part of `tn_screening`, empty a list with `[]` instead of deleting it. If you delete `exclude_regex` or `caution_regex`, the script stops with an error.
2. If you delete a whole block, check the commas: there must be a comma between blocks, and none after the last one.

> **Not legal advice.** These rules only help sort jobs. Check with an immigration lawyer or official government websites before you make big decisions.

### Step 8: Check that your settings file is still valid JSON

1. Save the file in TextEdit.
2. Run this check:

   ```bash
   python3 -I -m json.tool "$ALERTS/preferences.json" > /dev/null && echo "Looks good"
   ```

3. If it prints "Looks good", you are done. If it shows an error, it tells you the line number. The usual mistakes are a missing comma between items, an extra comma after the last item in a list, or curly quotes.

What the parts of this command mean:

- `-I` is a safety setting. It stops Python from loading stray files from the folder you are in.
- `json.tool` is a JSON checker that comes with Python.
- `> /dev/null` hides the file's text, so you only see "Looks good" or the error.
- `&&` means: only if the first part worked, do the next part.

---

## Part 4: Test it

Test in this order.

### Step 9: See how many careers pages are watched

```bash
python3 -I "$ALERTS/jobalert.py" --dry-run
```

`--dry-run` means "look, but change nothing". It prints a line like this (example numbers):

```text
Company careers pages watched: 0. Names waiting to be looked up: 25 (the next sweep looks them up).
```

- **careers pages watched**: companies whose careers page was already found.
- **names waiting to be looked up**: names on your list that the next sweep will look for.

**Before your first sweep, the first number is 0.** That is normal. Company names are looked up during a sweep. Run `--dry-run` again after the first sweep to see the real number.

### Step 10: Send a test alert to your phone

1. Open the **Reminders** app on your Mac once, so it loads your iCloud account.
2. Run:

   ```bash
   python3 -I "$ALERTS/jobalert.py" --test-alert
   ```

3. macOS may ask if Terminal may control Reminders. Click **OK**.
4. Wait about 1 minute. A test reminder should pop up on your iPhone. You can delete it.

### Step 11: Run your first sweep

```bash
python3 -I "$ALERTS/jobalert.py"
```

1. Keep Terminal open until you see a line with "Sweep done".
2. Look for a line like this one (example numbers):

   ```text
   Companies: 40 known, 26 careers pages watched (26 found this sweep; 512 already-open jobs recorded on first checks)
   ```

   - **known**: names on your list.
   - **careers pages watched**: names whose careers page was found.
   - **found this sweep**: careers pages found for the first time in this sweep.
   - **already-open jobs recorded**: jobs that were open before you started. You are not alerted about them.

3. **Expect few or no matches on the first sweep.** That is normal, because already-open jobs are recorded, not sent. New jobs show up in the next sweeps.
4. To see which companies were found, open the watchlist:

   ```bash
   open -e "$ALERTS/state/companies.json"
   ```

   A company with `"ats"` (the hiring system) and `"slug"` (the page name) is watched. A company without them was not found. Look only. To change this file, see [Troubleshooting](#troubleshooting).

5. Later, to see your matches:

   ```bash
   open -e "$ALERTS/digest.md"
   ```

If you later get too many wrong jobs, or none at all, go back to [Part 3](#part-3-your-settings) and change your settings. The next sweep uses the changes.

---

## Part 5: Alerts on your phone

There is nothing new to type in this Part. It explains how the alert reaches your iPhone.

1. **Why Reminders?** A message you send to yourself (like an iMessage) does not make your iPhone buzz. A reminder does. So the script creates a reminder in an iCloud list (the one named in `reminders_list`), due about 1 minute later. iCloud copies it to your iPhone, and the reminder goes off like an alarm.
2. **The list is made for you.** If the list does not exist, the script creates it inside your iCloud account, so it reaches your phone.
3. **Only new matches.** No new matches means no alert. That is normal.
4. **The title counts Canada and US jobs**, for example "(1 CA, 2 US)". If you only search one country, the other count is always 0.
5. **More than 5 matches?** The reminder lists the top 5 (you can change this number with `alert_top_n`, see Step 7). The last line says how many more are in `digest.md`.
6. **Your Mac shows a notification too**, with the number of matches and the top job.

Here is what an alert looks like:

![Example only, with made-up jobs and links: an iPhone lock screen shows a Reminders alert titled 3 new job matches (1 CA, 2 US). Opening it shows the top jobs, best fit first: a Registered Nurse in Winnipeg, a Data Analyst in Denver and an Office Coordinator in Boulder. Each job has its title, the company and city, and a web link. A tag in square brackets shows only if you turned on the optional US visa check](images/07-phone-alert-example.svg)

---

## Part 6: Turn on the schedule

![Example timeline from 7 AM to 9 PM with sweeps at 8:05 AM, 12:05 PM, 4:05 PM and 8:05 PM. Checks are free and fast, so you can also run it every hour. If the Mac is asleep, the sweep runs when it wakes. If the Mac is off, that sweep is skipped. No new jobs means no alert](images/08-daily-schedule.svg)

The template schedule runs a sweep at **8:05 AM, 12:05 PM, 4:05 PM and 8:05 PM** (example times), in your Mac's local time.

- If the Mac is **asleep** at that time, the sweep runs when it wakes up.
- If the Mac is **turned off**, that sweep is skipped. The next one runs on time.

### Step 12: Make your schedule file

The template has three placeholders. A placeholder is a word you replace. This step fills them in for you:

- `SCHEDULE_NAME` becomes your schedule name.
- `PYTHON_PATH` becomes where Python is on your Mac.
- `ALERTS_FOLDER` becomes your alerts folder.

1. Check your two names first:

   ```bash
   echo "$ALERTS" "$ALERTS_SCHEDULE"
   ```

   It should print your folder path and your schedule name. If it prints an empty line, see [Troubleshooting: A command says "No such file or directory"](#a-command-says-no-such-file-or-directory).

2. In Terminal, go to the project folder again (`cd`, a space, drag the folder in, then Return).
3. Make sure the LaunchAgents folder exists. LaunchAgents is the folder inside your home folder where every Mac looks for your own timer files. Its name and place are set by macOS, so use it as it is:

   ```bash
   mkdir -p ~/Library/LaunchAgents
   ```

4. Make the schedule file. `sed` is a tool that finds and replaces text. In the command:
   - `$ALERTS_SCHEDULE` is your schedule name.
   - `$(which python3)` is where Python is.
   - `$ALERTS` is your alerts folder.

   The new file gets your schedule's name.

   ```bash
   sed -e "s|SCHEDULE_NAME|$ALERTS_SCHEDULE|g" -e "s|PYTHON_PATH|$(which python3)|g" -e "s|ALERTS_FOLDER|$ALERTS|g" template/schedule.plist.example > "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
   ```

5. Check the file. `plutil -lint` checks a .plist file for mistakes:

   ```bash
   plutil -lint "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
   ```

   It should end with `OK`.

6. Check the Python path in it:

   ```bash
   plutil -extract ProgramArguments.0 raw "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
   ```

   It should print a path that starts with `/`, like `/usr/bin/python3`. Did it print nothing, or something else? Then type `which python3` in Terminal and copy the path it shows. Open the file and paste that path over the wrong one.

### Step 13: Switch the schedule on

1. Run:

   ```bash
   launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
   ```

   `bootstrap` means "load and turn on". `$(id -u)` fills in your Mac user number for you, so you do not type it. `gui/` plus your user number tells launchctl that this is your own timer, not one for the whole Mac.

2. Check that it is loaded:

   ```bash
   launchctl print "gui/$(id -u)/$ALERTS_SCHEDULE"
   ```

   If it prints a lot of details, the schedule is on. If it says "Could not find service", it is not loaded.

3. **Give the timer permission to use Reminders.** The timer runs Python directly, not Terminal, so macOS asks again. Stay at your Mac and start one sweep now. `kickstart` means "run it right now":

   ```bash
   launchctl kickstart "gui/$(id -u)/$ALERTS_SCHEDULE"
   ```

   If a pop-up asks if Python may control Reminders, click **OK**. The pop-up only appears when a sweep finds new matches, so it may come on a later run. Look out for it the first day.

If `bootstrap` says "Bootstrap failed: 5: Input/output error", the schedule is usually already on. Run the print command from item 2 above to check.

### Change the times, or run it more often

Checks are free and take seconds, so you can run the script more often to hear about jobs sooner.

1. Open the schedule file:

   ```bash
   open -e "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
   ```

2. Pick one way:
   - **Pick your own times.** In the `StartCalendarInterval` part, each line is one time. Change the `Hour` and `Minute` numbers. Hours use a 24-hour clock (16 means 4 PM). Copy a line to add a time. Delete a line to run less often.
   - **Run every hour.** Delete everything from `<key>StartCalendarInterval</key>` down to and including the `</array>` line after it. Put this line in its place. `3600` is the number of seconds in one hour:

     ```xml
     <key>StartInterval</key><integer>3600</integer>
     ```

3. Save the file and check it with `plutil -lint` (Step 12, item 5).
4. Pause the alerts and turn them back on, so launchd reads the new times:

   ```bash
   launchctl bootout "gui/$(id -u)/$ALERTS_SCHEDULE"
   launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
   ```

Every hour is plenty. Please do not run it every few minutes. The hiring systems are shared by many people, and new jobs do not appear that fast.

---

## Daily use

1. **Wait for a reminder on your iPhone.** Tap a link and read the job.
2. **Apply quickly** if it fits. Being early is the whole point.
3. **Add companies** whenever you find new ones you like (in `companies.txt` or `watch_companies`). The next sweep finds their careers pages.
4. **Once a week**, open `digest.md` or `jobs.csv` to see everything that was found.
5. **Too many wrong jobs?** Tighten your role words or places. **Too few?** Loosen them, or add more companies.

### Everyday commands

Type these in Terminal. Copy each line exactly.

| What you want | Command |
|---|---|
| Run a sweep now | `python3 -I "$ALERTS/jobalert.py"` |
| See how many careers pages are watched | `python3 -I "$ALERTS/jobalert.py" --dry-run` |
| Send a test alert to your phone | `python3 -I "$ALERTS/jobalert.py" --test-alert` |
| See all matches | `open -e "$ALERTS/digest.md"` |
| Edit your company list | `open -e "$ALERTS/companies.txt"` |
| Edit your settings | `open -e "$ALERTS/preferences.json"` |
| Read the log | `open -e "$ALERTS/logs/jobalert.log"` |
| Check the schedule is loaded | `launchctl print "gui/$(id -u)/$ALERTS_SCHEDULE"` |
| Pause the alerts | `launchctl bootout "gui/$(id -u)/$ALERTS_SCHEDULE"` |
| Turn the alerts back on | `launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"` |
| Run the scheduled job right now | `launchctl kickstart "gui/$(id -u)/$ALERTS_SCHEDULE"` |

### Change your settings later

1. Make a backup copy and open `preferences.json` (see [Step 5](#step-5-open-your-settings-file)).
2. Change what you need (see [Step 6](#step-6-change-the-main-settings)).
3. Run the JSON check (see [Step 8](#step-8-check-that-your-settings-file-is-still-valid-json)).
4. The next sweep uses your changes. You do not need to restart anything.

---

## What it cannot see

The script can only watch careers pages on **Greenhouse**, **Ashby** and **Lever**. It cannot watch:

1. **Companies on Workday.** Workday is very common at banks and big companies. Their job addresses contain `myworkdayjobs.com`.
2. **Companies with their own custom careers site**, or another hiring system.

The script does not tell you about jobs at these companies. You need to cover them yourself. Some ideas:

1. **Use the company's own job alert.** Many careers pages, including most Workday ones, have a button like "Get job alerts" or "Create job alert". Sign up with your email. This comes straight from the company, so it is still early.
2. **Make a bookmark folder.** In your web browser, save each of these careers pages in one bookmark folder. Once a day, open them all at once. In Safari, right-click the folder and choose **Open in New Tabs**.
3. **Keep the list in one place.** Write these companies in `companies.txt` as notes (lines that start with `#`), so you remember to check them by hand.
4. **Set a daily reminder** on your phone, for example "Check careers pages by hand", at a time that suits you.
5. **Sort by date.** On a careers page, sort the jobs by newest first if you can. Then you only need to look at the top few.

---

## Troubleshooting

### No reminder on my phone

1. **Maybe there were no new jobs.** The script only sends an alert when it finds new matches. Look at the end of `logs/jobalert.log`. A line like "Sweep done: 0 new matches" is normal.
2. **Send a test** with `--test-alert` (see [Everyday commands](#everyday-commands)). Wait about 1 minute.
3. **Open the Reminders app on your Mac** once, so it loads your iCloud account.
4. In Reminders, look for your alerts list (the name in `reminders_list`) under **iCloud** (not "On My Mac").
5. On the iPhone, open **Settings, then Notifications, then Reminders**, and make sure notifications are on.
6. Make sure the Mac and iPhone use the **same Apple Account**, and Reminders is on in iCloud settings on both.

### No jobs found at all

1. **First sweep?** Already-open jobs are recorded, not sent. Wait for new jobs to be posted. See [What happens on the first check](#what-happens-on-the-first-check).
2. **Is anything watched?** Run `--dry-run`. If it says 0 after a sweep, none of your companies were found. Check that they use Greenhouse, Ashby or Lever (see [Step 3](#step-3-pick-good-companies)).
3. **Are your filters too tight?** Check that `role_title_regex` covers the job titles you want, and that your `match` words fit the way these companies write their job locations. Look at a few real jobs on their careers pages to see.
4. **Did you set `posted_since`** to a date in the future by mistake?

### A company is not found, or the wrong company is found

The script guesses the page name from the company name. Sometimes the guess is wrong.

1. **Find the real page name.** Open the company's careers page, click a job, and look at the web address. In `jobs.lever.co/acme/...` or `jobs.ashbyhq.com/acme/...` or `job-boards.greenhouse.io/acme/...`, the page name is `acme`.
2. **Open the watchlist** with `open -e "$ALERTS/state/companies.json"`.
3. **Find the company's block.** It starts with the company name in lower case, for example `"example robotics": {`.
4. **Add or fix two lines inside that block:**
   - `"ats"` is the hiring system: `"greenhouse"`, `"ashby"` or `"lever"`, in lower case.
   - `"slug"` is the page name.

   For example:

   ```json
   "example robotics": { "name": "Example Robotics", "ats": "lever", "slug": "exrobotics" },
   ```

   Keep the other lines that are already there, with one exception: if you changed `"ats"` or `"slug"` and the block has a `"watching_since"` line, delete that line. Then the next sweep treats the right page as a first check and records its already-open jobs, instead of sending them all to you as new. Put a comma between items.

5. **Check the file** with the JSON check from [Step 8](#step-8-check-that-your-settings-file-is-still-valid-json), but with `state/companies.json` in place of `preferences.json`.

If this file ever gets broken, the script starts a new watchlist and rebuilds it from your company names. You do not get old jobs again, because `state/seen.json` remembers them.

### I want to stop watching a company

1. Remove its name from `companies.txt` and `watch_companies`. If it comes from your applications spreadsheet, set `watch_tracker_companies` to `false` (or accept that it stays).
2. Delete the watchlist file. The next sweep rebuilds it from your remaining names:

   ```bash
   rm "$ALERTS/state/companies.json"
   ```

   (`rm` deletes a file for good. It does not go to the Trash.) You will not get old jobs again, because `state/seen.json` remembers them.

### Permission pop-ups

1. macOS may ask if Terminal or Python may control **Reminders**. Click **OK**.
2. Terminal and the timer (Python) each need their own permission.
3. If you clicked "Don't Allow" by mistake, open **System Settings, then Privacy and Security, then Automation**. Find Python or Terminal and turn on **Reminders**.
4. If the log says "timed out (macOS may be waiting for Reminders permission)", a pop-up is waiting for you. Look for it on screen.

### A command says "No such file or directory"

1. Run `echo "$ALERTS" "$ALERTS_SCHEDULE"`. If it prints an empty line, Terminal has not loaded your names. Run `source ~/.zshrc`, or open a new Terminal window.
2. Still empty? Do Step 1 again, items 5 to 7.
3. If your Mac uses the older `bash` shell instead of `zsh`, use `~/.bash_profile` in place of `~/.zshrc`. Step 1, item 5 shows how to check.

### The script shows errors

1. Read the logs in the `logs` folder inside your alerts folder:
   - `jobalert.log`: the main diary of each sweep.
   - `launchd.out.log` and `launchd.err.log`: extra output from scheduled runs.
2. **"Missing or invalid settings file"**, followed by the path to `preferences.json`: the settings file is missing or has a typo. Run the JSON check from [Step 8](#step-8-check-that-your-settings-file-is-still-valid-json), or put your backup copy back.
3. **"Could not read the applied-jobs tracker"** can mean:
   - the path is wrong,
   - the tab name does not match,
   - the file is open in Excel,
   - or macOS blocked the folder.

   See [Skip jobs you already applied to](#optional-skip-jobs-you-already-applied-to).
4. **"Another sweep is running; exiting."** means two runs tried to start at once. This is safe. The second one just stops.
5. **"Could not reach the careers sites"** or **"Could not read N careers page(s)"** means a site did not answer, usually because the internet was not ready (for example, right after the Mac woke up). The next sweep tries again. If the same company shows up in "Could not read" every time, its page name may have changed. See [A company is not found, or the wrong company is found](#a-company-is-not-found-or-the-wrong-company-is-found).
6. **Scheduled runs stopped after a Python update?** The schedule uses the exact Python path from Step 12. If you moved or removed that Python, make the schedule file again (Step 12), then pause and turn the alerts back on.
7. Still stuck? Open an issue on this guide's GitHub page and paste the last lines of `logs/jobalert.log`. Remove any personal details first.

### My Mac was asleep or off

1. **Asleep:** the missed sweep runs when the Mac wakes up.
2. **Turned off:** that sweep is skipped. The next one runs on time.

---

## Turn it off or remove it

### Pause for a while

```bash
launchctl bootout "gui/$(id -u)/$ALERTS_SCHEDULE"
```

`bootout` means "unload and turn off". Turn it back on later:

```bash
launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
```

### Remove everything

Follow these steps in order. `rm` deletes a file, and `rm -r` deletes a folder. Both delete for good. Nothing goes to the Trash.

1. Pause the alerts (the command above).
2. Delete the schedule file:

   ```bash
   rm "$HOME/Library/LaunchAgents/$ALERTS_SCHEDULE.plist"
   ```

3. Delete your alerts folder. **This also deletes your saved matches, settings and company list.** Want to keep them? First copy `digest.md`, `jobs.csv`, `preferences.json` and `companies.txt` somewhere else:

   ```bash
   rm -r "$ALERTS"
   ```

4. Optional: delete your alerts list in the Reminders app.
5. Optional: remove the two `export ALERTS` lines from `~/.zshrc` (or `~/.bash_profile`). Open it with `open -e ~/.zshrc`, delete the two lines, and save.

---

## Keep your data private

1. Your alerts folder holds your settings, your company list and your matches. Your applications spreadsheet holds your job history. Do not share these.
2. If you share this guide, share only `README.md`, the `template` folder and the `images` folder. The guide needs the `images` folder for its pictures.
3. Never share your resume, your own `preferences.json`, `companies.txt`, `digest.md`, `jobs.csv` or your applications spreadsheet. Check the folder for these before you zip it or upload it.
