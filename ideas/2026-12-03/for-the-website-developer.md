# Request for whoever maintains the Smokin' Notes website: save a listening position per student

Our notes pages now carry an audio player (a "Listen" bar at the bottom of the page). It already remembers where a
student stopped, in that one browser. We would like a logged-in student to be able to continue on another device.
The player is ready for this; the website needs to store one small value per student per page and hand it back.

## What the player needs

Two functions on any page that shows a notes file. The player calls them; it never needs to know who the student is.

```js
window.ListenSync = {
  // return the value last saved for this student and this page, or null
  load: function (key) {
    return fetch('/api/listen-place?key=' + encodeURIComponent(key), { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : null; });
  },
  // store the value; called on pause, on a new section, when the page is left, and every 15 s while playing
  save: function (key, place) {
    return fetch('/api/listen-place?key=' + encodeURIComponent(key), {
      method: 'PUT', credentials: 'same-origin', keepalive: true,      // keepalive: it also fires as the page closes
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(place)
    });
  }
};
window.dispatchEvent(new Event('listensync'));   // tells the player the functions are there, whenever this runs
```

The address `/api/listen-place` is only an example: any route works, as long as the two functions do their job.

## What the website needs

1. **Storage**: one row per student per page: the student's id, `key` (text, up to about 120 characters, for example
   `GEB3373-263-Exam3-CAGEandAAAFrameworks-Part3-Full`), the value (JSON, under 250 bytes), and when it was saved.
2. **A route** that reads and writes that row for the logged-in student, using the session the site already has.
   A visitor who is not logged in gets nothing back and nothing stored.
3. **The snippet above** on pages that show notes.

The value is opaque to the site: store it and return it unchanged. It looks like
`{"v":1,"style":"full","voice":"Leda","i":3,"t":41,"k":3,"f":0.456,"title":"…","n":5,"at":1796327564162}`,
or `{"v":1,"done":true,"at":…}` once the chapter has been heard to the end. It holds nothing personal.

## One question back to us

How does a notes HTML file reach the student's screen: is it part of a page the site renders, loaded inside a frame,
or opened straight from file storage? If it sits in a frame from a different address than the site, the two functions
have to be offered inside that frame, and we can adapt the player to whatever is simplest on your side.
