"""Small inline icons shared by the gallery and standalone pages."""
PATHS = {
    "star": "M12 2 15 9 22 9.6 16.6 14.4 18.3 22 12 18 5.7 22 7.4 14.4 2 9.6 9 9Z",
    "github": "M12 1a11 11 0 0 0-3.48 21.44c.55.1.75-.24.75-.53v-2.06c-3.06.66-3.7-1.3-3.7-1.3-.5-1.27-1.22-1.61-1.22-1.61-1-.68.08-.67.08-.67 1.1.08 1.68 1.14 1.68 1.14.99 1.68 2.58 1.2 3.21.92.1-.71.38-1.2.7-1.47-2.44-.28-5.01-1.22-5.01-5.44 0-1.2.43-2.18 1.13-2.95-.11-.28-.49-1.4.11-2.91 0 0 .92-.3 3.03 1.13a10.5 10.5 0 0 1 5.5 0c2.1-1.43 3.02-1.13 3.02-1.13.6 1.51.23 2.63.12 2.91.7.77 1.13 1.75 1.13 2.95 0 4.23-2.58 5.16-5.03 5.43.4.34.75 1.01.75 2.04v3.02c0 .29.2.64.76.53A11 11 0 0 0 12 1Z",
    "external": "M6 18 18 6M7 6H18V17",
    "search": "M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0ZM16 16l5 5",
    "grid": "M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z",
    "list": "M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13",
    "close": "M5 5l14 14M19 5 5 19",
    "chart": "M4 20v-7m5 7V4m6 16V9m5 11V6",
    "code": "M7 7l-5 5 5 5M17 7l5 5-5 5M14 4l-4 16",
    "video": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM10 8l6 4-6 4Z",
    "left": "M15 5l-7 7 7 7",
    "right": "M9 5l7 7-7 7",
    "play": "M6 4l13 8-13 8Z",
    "pause": "M6 4h4v16H6ZM14 4h4v16h-4Z",
    "restart": "M3 4v6h6M3.5 10a9 9 0 1 1 2 8",
    "finish": "M4 5l11 7-11 7ZM19 5v14",
    "expand": "M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6",
}

def icon(name):
    style = 'fill="currentColor"' if name in ("star", "github", "play", "pause") else (
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"')
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" {style}><path d="{PATHS[name]}"/></svg>'
