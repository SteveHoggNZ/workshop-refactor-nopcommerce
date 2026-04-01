* Use LSP
 * "Can you use this LSP VSCode extension?"
  * Deferred tools are tools that aren't loaded into my context by default — they're registered but kept "on the shelf" to save context window space. I must explicitly load them with tool_search before I can call them.
  * My system instructions contain an explicit list of all available deferred tools. I see the names but not the full schemas.
* Add skills
 * /context-dump
 * /gemini-review

```
I'd like to create a skill `/context-dump <description>` that uses npm's repomix to output /tmp files with that context
```

```
I'd like to create a skill that uses the new /context-dump skill to provide content to Google Gemini (using a gemini key env var), and sends a request to Gemini for review e.g.

`/gemini-review please review the strategic alignment of the xyz plan`
```
