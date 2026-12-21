# Adding a new reference site

Do these steps in order. Keep each site in its own file under `references/`.

1. **Add the URL.** Note the base URL and the author.
2. **Browse it with a browser tool.** The sites are usually JavaScript-rendered, so a plain fetch shows little.
   Check `/sitemap.xml` and the page's static HTML first: they often list every route without needing JavaScript.
3. **Record the route pattern.** Hash routes (`#/slug/1`), clean paths (`/slug`), or none (single-page app with no
   deep links). Say which step or tab a trailing number means.
4. **Record what is interactive.** Open two or three lessons and write down what the user can really do: step
   buttons only, sliders, editable parts, 3D orbit, a packet table. Write "not verified" for anything you did not try.
5. **Create `references/<domain>.md`** with these sections: base URL, route pattern, interactivity, quirks, and a
   topic-to-URL table (topic keywords, lesson title, URL).
6. **Add a topic mapping line** in the table in `SKILL.md` step 1 pointing at the new file.
7. **Update the `description` keywords** in the `SKILL.md` frontmatter so the skill triggers on the new topics.
8. **Test** with one question from the new domain: check the explanation format, the visual and that the link opens.
