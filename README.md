# Summer 2027 Internship Tracker

A phone-friendly page of Summer 2027 software, hardware and AI/ML internships that updates itself every day.

- **Finds jobs daily:** a GitHub Action pulls the public [SimplifyJobs Summer 2027 list](https://github.com/SimplifyJobs/Summer2027-Internships) each morning. It keeps U.S., Master's-eligible roles and drops citizenship-only ones.
- **Filter on your phone:** quick buttons for Austin, Texas, Remote, Boston, Bay Area, Seattle, 🔧 Hardware picks, New (7 days), Not applied and Applied, plus search, type, fit and sort.
- **Track applications:** set each role's status (Applied, Interview…). It's saved in your browser. Use "Copy my progress" to move it to another device, or paste it into `docs/data/applied.json` so every device sees it.

## One-time setup (about 10 minutes)

1. **Create the repo.** On github.com, click **New repository**. Name it `internship-tracker`, make it **Public** (free GitHub Pages needs public), and click **Create**.
2. **Upload the files.** On the new repo page, click **uploading an existing file**. Drag in everything from this folder, including the hidden `.github` folder, then click **Commit changes**.
   - If `.github` doesn't upload (some computers hide dot-folders), create it by hand: **Add file → Create new file**, name it `.github/workflows/update.yml`, paste in the contents of that file, and commit.
3. **Let the Action save updates.** Go to **Settings → Actions → General → Workflow permissions**, choose **Read and write permissions**, and click **Save**.
4. **Turn on the website.** Go to **Settings → Pages**. Under Source, choose **Deploy from a branch**, then branch **main** and folder **/docs**, and click **Save**. After a minute your page is at `https://<your-username>.github.io/internship-tracker/`.
5. **Run the first update.** Go to **Actions → Update internships → Run workflow**. After that it runs on its own every morning.

Bookmark the page on your phone (Share → Add to Home Screen) and it works like an app.

## Changing what it looks for

Edit `scripts/update.py`. The filters (term, locations, excluded titles) and the fit scoring are at the top. Commit the change and the next run uses it.

## Files

| File | What it does |
| --- | --- |
| `docs/index.html` | The page you open |
| `docs/data/jobs.json` | The job list, rewritten daily by the Action |
| `docs/data/applied.json` | Your applied list, shared across devices (edit it on GitHub) |
| `scripts/update.py` | Fetches, filters and scores the jobs |
| `.github/workflows/update.yml` | Runs the update every day |

Note: the repo is public, so anyone with the link can see the job list and your `applied.json`. It holds no personal info beyond which jobs you applied to.
