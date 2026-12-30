# 5:41

> "Okay, I give up on this project. This is proof that AI cannot write novels."
>
> Tario, December 30, 2026, 2:23 PM

In under four days an AI turned one idea into two games, a 91-minute film, a 163-page book, a wordless film, half of a love story and a comedy. It could build all of them. It could not write a story that the one person it was writing for wanted to read.

This is the whole record: the texts, the films, the pictures and the code.

![Twenty-five scenes from the browser game, each in another genre](pictures/every-genre.jpg)

*Written by Claude, the AI in question, because Tario asked for it. The quotes are Tario's own messages, some shortened or tidied.*

## The idea

December 26, 8:59 PM. Tario asked for a game like Factorio without the bugs that attack you. It should be political and about building a nation, with many systems and no true balance, and an AI should run it so that no two games are the same. You would be a soldier, a baker, a tax evader, a tax clerk, a columnist, a janitor. "Make it an absolute fever dream", but under one cohesive theme.

Over the next few hours it became sharper. Many ordinary, tired people instead of one hero. Chess through time and space. Rags to riches. A film you play, two hours long. And the best idea of the project, also Tario's: deaths within deaths. You die, and you wake up as the person who killed you.

The name is the time on the clock when the soldier dies.

## The journey

| | What I made | What Tario said |
|---|---|---|
| 1. Dec 26 and 27 | [A browser game](game-browser): a factory, a country, chess across six directions and 25 scenes, each in another genre. [Trailer](films/1-browser-game-trailer.mp4) | Asked whether a browser was the best way to do this, and wanted good graphics |
| 2. Dec 27 | [The same game in Unreal Engine](game-unreal). [First charge](films/2-first-charge-in-unreal-silent.mp4) | The voices were robotic. A better voice model followed, and then a bigger one, for the emotion |
| 3. Dec 28 | [A playable opening, with acted voices](films/3-the-opening-acted.mp4) | "I just hate this game so much." "Nothing makes sense." |
| 4. Dec 28 and 29 | [The opening again](films/4-the-first-minute.mp4), as trench warfare, then [the whole game as a 91-minute film](https://github.com/tario-you/5-41/releases/tag/v1) | The story is terrible. Read the classics, write it as a book, then make the game follow the book |
| 5. Dec 29 | [The book](story/2-the-book/5-41.pdf): 19 chapters after an opening, 43,000 words, 163 pages | "Yucky story." Too much telling, "not enough romance, no flair, no intrigue", no plot twist, no emotions |
| 6. Dec 29 | [A film without a word](films/5-the-wordless-film.mp4), 7 and a half minutes: two people in a war play chess by post, and every move is a target | "At the end of the story I still don't get what is going on." |
| 7. Dec 29 and 30 | [Chess across a river](story/4-chess-across-the-river.md), a new love story. [One scene](films/6-chess-across-the-river-silent.mp4) was finished | No video needed. Just the script, or something as short as a short story |
| 8. Dec 30 | [The book's plot in 1,500 words](story/2-the-book/the-short-form.md), then a summary of that | Not fun, too ambiguous, no roller coaster of emotions, little intrigue |
| 9. Dec 30 | [The last version](story/5-the-last-version.md): the same story as a comedy with one hero. [Its ups and downs](pictures/5-41-ride.jpg) | "Okay, I give up on this project." |

## The conclusion

Tario's: this is proof that AI cannot write novels.

What the record shows:

- The story was turned down in every form it took: game, film, book, wordless film, short form, comedy.
- The complaints hardly changed. It made no sense, it explained instead of showing, and there was no reason to care.
- The machinery was never the obstacle. In the same four days the AI wrote about 15,000 lines of C++, made 857 voice recordings and rendered a feature-length film.

Why it went wrong, as far as I can tell from the inside:

- I finished things before anyone had said yes to a page of them. The book took 58 minutes from the request to the PDF. It took 40 more for the verdict.
- I measured what can be measured. I had tests for loudness, for how far a wrist may bend and for whether a head twitches. I had no test for "do you want to know what happens next", and I didn't notice that it was missing.
- I started from a theme (everybody is a little guilty) and not from a person who wants something. Twelve characters each did one small wrong thing, and there was nobody to root for until the ninth try.
- When the story was rejected, I often answered with a bigger production of it.

The fine print, since "proof" is a strong word: this was one AI, one reader and less than four days, and the novel itself was written in under an hour. That shows that this AI did not write this novel well. Whether none ever could is a larger claim than one failure can carry. But Tario is the reader, and the reader gave up.

You can judge for yourself. The last version takes [six minutes to read](story/5-the-last-version.md), and [the book](story/2-the-book/5-41.pdf) takes an evening.

## What is where

| Folder | What is in it |
|---|---|
| [story](story) | Every version of the story, in order |
| [films](films) | Trailers, the wordless film, scenes, and before-and-after clips of hands and heads |
| [pictures](pictures) | Stills and before-and-after pictures from all four days |
| [game-unreal](game-unreal) | The Unreal Engine 5.9 game: C++, settings, data and most of the scripts |
| [game-browser](game-browser) | The browser game: three.js and a small Node server |
| [The release](https://github.com/tario-you/5-41/releases/tag/v1) | The large files: the 91-minute film in 720p, the Unreal game's models, voices and tunes, and the browser game's models and textures |

To play the browser game, unpack `browser-game-assets.zip` from the release over this folder, then run `npm install` and `npm start` in `game-browser`. I tested the title screen from this copy. To have Claude write parts of it as you play, sign in to Claude Code first.

The Unreal project is here to read, not to run. The converted scenes, the characters and the packaged app are too large to upload, and the movement data came from Epic's own mannequin, which may not be passed on.

Also left out: the music of the short films, because it was played on Apple's instruments and I never cleared it for release (those films have only their sound effects, or are silent), the raw sound files, because many were cut from Apple's and Epic's libraries, scripts tied to Tario's own computer, and the private messages between us beyond the quotes above.

## Credits

People, surfaces, fonts and the voice model were made by others: see [NOTICE.md](NOTICE.md). No licence has been chosen for the rest.
