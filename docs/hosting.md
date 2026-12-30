# Where the videos are

No video file is in Git. `.gitignore` refuses `*.mp4`, `*.mov`, and `*.webm`.

## Reference videos: GitHub Release assets

Each reference video is an asset of a GitHub release of this repository. The
name of the asset is the `reference.file` value in the `reference.json` of the
example. The same file holds the SHA-256 of the asset.

Download the assets into one folder. Then give that folder to the render
check:

```sh
gh release download <tag> --dir references
python3 eval/render_check.py --reference-dir references
```

## Copies on YouTube

YouTube holds a copy of each example video for viewing. The example pages
link to them. The release assets stay the reference files for the render
check, because YouTube encodes each video again.

## Why release assets

Limits from GitHub Docs, read on 2026-12-30:

| Option | Limit | Result |
|---|---|---|
| Release assets | Each file under 2 GiB. Up to 1000 assets for each release. No limit on the total size or on bandwidth. | Used. |
| Actions artifacts | Kept 90 days by default. 1 to 90 days for a public repository. | Only for the output of a check run. |
| Git LFS | 10 GiB of storage and 10 GiB of bandwidth each month for a free organization. | Not used. |
| Files in Git | Warning above 50 MiB. Blocked above 100 MiB. | Not used for video. |

## Renders that you make

`eval/render_check.py` writes to `out/`. Git ignores this folder.
