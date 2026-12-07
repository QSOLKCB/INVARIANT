"""Retain captured process evidence even when a timeout interrupts execution."""
import base64
import subprocess


def capture_run(cmd, row, *, cwd, timeout):
    try:
        run = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        row.update(outcome='timeout', exit_code=None, timeout_seconds=exc.timeout)
        for name in ('stdout', 'stderr'):
            stream = getattr(exc, name)
            if isinstance(stream, bytes):
                # TimeoutExpired can contain bytes even with text=True, including
                # a truncated multibyte character. Keep the exact bytes as well.
                row[name] = stream.decode('utf-8', errors='replace')
                row[name + '_base64'] = base64.b64encode(stream).decode('ascii')
            else:
                row[name] = stream if stream is not None else ''
        raise
    row.update(outcome='exited', exit_code=run.returncode,
               stdout=run.stdout, stderr=run.stderr)
    return run
