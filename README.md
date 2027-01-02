# Vijay Pagare

This is the source code for my personal website/blog built with [Hugo](https://gohugo.io) and the [Hugo Bear Blog theme](https://github.com/janraasch/hugo-bearblog). Deployed on [Vercel](https://www.vijaypagare.in/).

## 🚀 Features

- Super lightweight & fast static site
- Minimalist design inspired by Bear Blog
- SEO-friendly and responsive
- Easy to maintain & deploy

## 🛠 Local Development

1. **Clone the repository (including the theme submodule)**  
   ```bash
   git clone --recursive https://github.com/pagarevijayy/vijay-pagare-blog.git
   cd vijay-pagare-blog
   ```

   > **Important:** The `hugo-bearblog` theme in `themes/hugo-bearblog` is a Git submodule. If you already cloned the repository without `--recursive`, initialize it before running Hugo, otherwise pages will not load locally (`found no layout file` warnings / missing `index.html`):
   > ```bash
   > git submodule update --init --recursive
   > ```

2. **Install Hugo**  
   Follow [Hugo installation instructions](https://gohugo.io/getting-started/installing/).

3. **Start the development server**  
   ```bash
   hugo server -D
   ```
   Your site will be available at [http://localhost:1313](http://localhost:1313).

## 📦 Deployment

Run the following to generate a production build:

```bash
hugo --gc --cleanDestinationDir --minify
```

The output will be in the `public/` folder. You can deploy this to GitHub Pages, Netlify, Vercel, or any static hosting provider.

**Vercel Deployment**

```
# Important

For the Vercel build to succeed, you must set an environment variable
named HUGO_VERSION in your Vercel project settings.  

This value should exactly match the Hugo version you use locally.

Example:
HUGO_VERSION = 0.171.2
```

## 🔄 Freshness & Drift Check

Positioning, experience duration, impact metrics, and proof-linked capabilities live in `data/profile.toml`. Project metadata (`status`, `stage`, `last_synced`, `visibility`, `milestone`, `proof`) lives in `content/projects/*.md`.

```bash
hugo --gc --cleanDestinationDir --minify
python3 scripts/check_drift.py --check-links
```

`.github/workflows/drift-check.yml` runs this on PRs/pushes and audits external URLs weekly.
## 📄 License

This project is released under the MIT License.


Extra notes - 

For generating dates via terminal - `date +"%Y-%m-%dT%H:%M:%S%z" | sed 's/00$/:00/'`
