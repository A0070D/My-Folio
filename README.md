# A Book of Pages

A minimal blog set like the page of a book. You write plain text files; GitHub turns them into the website.

## One-time setup

1. Create a free account at github.com and make a new repository (public, any name).
2. Choose "uploading an existing file" on the new repository page, and upload everything in this folder, including the hidden `.github` folder. (If your system hides it, upload via the desktop app, or drag the whole folder.)
3. In the repository, open Settings, then Pages, and set Source to "GitHub Actions".
4. Open the Actions tab and wait for "Publish site" to show a green tick. Your address appears under Settings, then Pages.
5. Open `build.py` and change `SITE_TITLE` and `TAGLINE`. If you wish for an RSS feed, set `SITE_URL` to your address.

## Writing a post

1. Create a file in the `posts` folder, for example `on-patience.md`, beginning with:

       ---
       title: On Patience
       date: 2026-12-20
       ---

   then write beneath it. The filename becomes the web address.
2. In the repository, open `posts`, choose Add file, then Upload files, and commit.
3. Within a minute the page is live and listed in the contents.

To edit a post, open its file on GitHub and use the pencil icon. To remove one, delete the file.

## Notes

- A file whose name begins with an underscore (`_draft.md`) is not published. Rename it when ready.
- For pictures, create a folder `static/images`, upload the file, and write `![A description](images/photo.jpg)` in the post.
- To preview on your own machine: `pip install markdown`, then `python build.py`, then open `site/index.html`.
