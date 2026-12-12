# Short production inputs

Create one folder per Short under content/shorts/<short_id>/.

Required files:
- script.json: title and timed Arabic captions.
- voice.mp3: approved narration audio.

Optional file:
- background.mp4: a properly licensed background clip. It is center-cropped to 9:16. Without it, the renderer uses a plain dark background.

Example script.json:

    {
      "title": "عنوان الشورت",
      "captions": [
        { "start": 0.0, "end": 2.8, "text": "النص الأول" },
        { "start": 2.8, "end": 6.0, "text": "النص الثاني" }
      ]
    }

Caption times are seconds from the start of the voice track. Keep captions ordered and non-overlapping. The renderer checks their timing against the audio duration.

To render, open the repository Actions tab, choose Render YouTube Short, select Run workflow, and enter the folder name as short_id. The MP4 is attached to the completed workflow run as an artifact for seven days.

This workflow only renders and stores a file. It does not upload, schedule, or publish to YouTube.
