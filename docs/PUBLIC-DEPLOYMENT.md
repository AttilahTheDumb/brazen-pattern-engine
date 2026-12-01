# Public study and local console

GitHub Pages publishes the single reviewed file at `demo/index.html`. It displays two invented measurements. The page can be opened directly from disk. Its content security policy blocks outbound connections. The Pages workflow copies only that file and creates the Pages marker after the engine tests pass.

Run `python -m app.server` locally for the working pattern editor and API. Keep private measurement records and fitting photographs outside this repository.

## Hosting and recovery

Render is a separate service with its own credentials and deployment lifecycle. Removing a browser connection leaves the remote service running until its operator retires it. Verify account ownership before submitting private material or changing the backend. A health response alone cannot establish ownership.

Before making the source private, preserve a restricted repository backup and decide whether to keep the public study online. To keep it, serve only the reviewed demo file from a separate clean history and verify the new URL. To retire it, record the current Pages URL and last successful deployment. A previous public clone may retain the kernel after a visibility change.

For rollback, retain the previous Pages artifact and deployment identifier. Restoring the former interactive console would reconnect browsers to its configured backend. Verify control of that backend before restoring the connection.
