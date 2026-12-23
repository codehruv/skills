# youtube-transcribe

An agent skill that turns a caption file, text you paste from YouTube's transcript panel or your own recording into readable Markdown. Give it the video's address and every paragraph links back to its moment.

It removes the repeated lines in YouTube's automatic captions, says where the text came from, and lists the names and numbers it isn't sure about. It never makes up words it hasn't seen.

Try: *"Transcribe captions.vtt from my talk and pull three quotes with timestamps."*

```
/plugin install youtube-transcribe --marketplace codehruv/skills
```

You need [uv](https://docs.astral.sh/uv/). Transcribing a recording also downloads a speech model the first time.

## Please be fair to creators

Transcripts are copies of someone's work. Use your own videos, get permission, or check the license before you republish one. [YouTube's terms](https://www.youtube.com/t/terms) restrict automated access and downloads, so this skill doesn't fetch anything from YouTube. If you own the video, you can download its captions from YouTube Studio. This isn't legal advice.

Recordings are transcribed with [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT). Not affiliated with YouTube or Google.

Questions or problems? [Open an issue](https://github.com/codehruv/skills/issues).
