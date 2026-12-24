# Every parameter

`POST https://loopling.ai/v1/video/generations`, as JSON. Most of the fields, in one valid request:

```json
{
  "model": "seedance-2.6-flash",
  "prompt": "The paper boat drifts across the puddle as rain begins to fall",
  "first_frame_url": "https://raw.githubusercontent.com/loopling-ai/seedance-2.5-api/main/assets/seedance-2.5-flash-paper-boat.webp",
  "resolution": "720p",
  "duration": 5,
  "generate_audio": true,
  "seed": 7,
  "output_format": "mp4",
  "return_last_frame": true,
  "user": "u_58211",
  "metadata": {
    "order": "A-1042"
  }
}
```

| Field | Type | Left out | |
| --- | --- | --- | --- |
| `model` | string | Required | One of the seven [ids](../README.md#which-model) |
| `prompt` | string | | Up to <!-- prices:start chars model=seedance-2.6 -->15,000<!-- prices:end --> characters. Optional with a first frame, or an image or video reference |
| `resolution` | string | `720p` | `480p`, `720p`, `1080p`, `4k`, [as the model has them](size-and-length.md) |
| `aspect_ratio` | string | `16:9`, or your frame's or source's shape | `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, [`adaptive`](size-and-length.md#adaptive) |
| `duration` | integer | `5` | Whole seconds. Leave it out of an edit |
| `generate_audio` | boolean | `true` | `false` for a [silent clip](sound-and-dialogue.md#a-silent-clip) |
| `seed` | integer | One we pick | −1 to 2147483647. −1 also means "pick one" |
| `first_frame_url` | string | | The picture [the clip opens on](image-to-video.md) |
| `last_frame_url` | string | | The picture it ends on. Needs a first frame |
| `reference_image_urls` | list | | [References](reference-to-video.md). Not beside frames |
| `reference_video_urls` | list | | Not with a `task` |
| `reference_audio_urls` | list | | On the 2.0 models, needs an image or a video beside it |
| `task` | string | `generate` | [`extend` or `edit`](extend-and-edit.md) |
| `video_url` | string | | The clip to extend or edit |
| `draft`, `draft_id` | boolean, string | | `seedance-2.5` alone: [drafts](https://github.com/loopling-ai/seedance-2.5-api/blob/main/docs/drafts.md) |
| `output_format` | string | `mp4` | `mp4` or `mov` |
| `return_last_frame` | boolean | `false` | Adds `video.last_frame_url`, a PNG |
| `webhook_url` | string | | A public `https` address [told when the clip ends](polling-and-webhooks.md#be-told-webhook_url) |
| `user` | string | | Your own id for [the person the clip is for](rate-limits.md#an-app-with-many-users), 1 to 128 characters |
| `metadata` | object | | Up to 4 KiB of your own, given back in `request.metadata` |

Every `…_url` takes a public link or the `file_…` id of [a file you uploaded](upload-files.md).

Headers: `Authorization: Bearer $LOOPLING_API_KEY`, `Content-Type: application/json`, and, optional, [`Idempotency-Key`](errors-and-retries.md#idempotency-key).

## Every call

| Call | What it does |
| --- | --- |
| `POST /v1/video/generations` | Start a clip |
| `GET /v1/video/generations/{id}` | Read its status, then its link |
| `GET /v1/video/generations/{id}/content` | Download it |
| `POST /v1/video/generations/{id}/cancel` | Stop it, if it has not been sent yet |
| `DELETE /v1/video/generations/{id}` | Delete the finished file |
| `POST /v1/files` | Upload a picture, a video or a sound |
| `GET /v1/files/{id}`, `DELETE /v1/files/{id}` | Read or delete an upload |
| `GET /v1/models` | Models, limits and prices. No key needed |
| `GET /v1/me` | Balance, and this key's spend |
