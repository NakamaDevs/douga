# The ElevenLabs key

You need this page only for ElevenLabs. The default voice is Kokoro. It runs on your
computer and needs no key: see [kokoro-voice.md](kokoro-voice.md).

The rule: the key is never in the repository, in a file, in a log, in a
message, or in a command line. 1Password holds it and gives it to one command
at a time.

## Set up, one time

1. Install the 1Password CLI (`op`) and turn on its desktop app integration.
2. Save the ElevenLabs API key as an item in 1Password.
3. Copy the example file and put in the reference of your item:

   ```sh
   cp .env.op.example .env.op
   ```

   ```text
   ELEVENLABS_API_KEY=op://VAULT/ITEM/FIELD
   ```

`.env.op` holds a reference, not the key. Git ignores it all the same, because
a reference names your vault and your item. Only `.env.op.example` is in Git.

## Run a paid command

```sh
python3 tools/keyed.py -- python3 tools/voice.py speak DIR --engine elevenlabs --pay
python3 tools/keyed.py -- python3 tools/music.py generate DIR --pay
```

`tools/keyed.py` runs `op run --env-file .env.op -- COMMAND`. 1Password asks you
to approve, then gives the key to that one command only. The script does not
read the file or the key. You can also run `op run` yourself.

A dry run needs no key. Do not use `keyed.py` for it.

## When the Mac is locked

`op` waits with no message when the Mac is locked or the approval window is not
answered. `keyed.py` stops after 60 seconds and says so. Nothing is sent. Unlock
the Mac, approve 1Password, and run the command again.

## Rules for an agent

- Never read or print `.env.op`, the key, or the output of `op read`.
- Never put the key in a command, a file, a commit, a log, or a message.
- If 1Password does not answer in 60 seconds, stop and tell the person to
  approve it. Do not find another way to get the key.
- Use one `keyed.py` command for one paid step. Each command needs its own
  approval.

## Without 1Password

A person can set `ELEVENLABS_API_KEY` in their own shell for one session. The
tools read it from the environment. Do not write it to a shell profile that is
in a repository.
