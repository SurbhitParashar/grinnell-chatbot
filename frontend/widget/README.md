# Embedding the Widget

Add this before `</body>` on the college website pages:

```html
<script>
  window.COLLEGE_CHATBOT_API = "https://chatbot-api.yourcollege.edu";
</script>
<script src="/assets/chatbot-widget.js"></script>
```

Serve `chatbot-widget.js` from your CMS/static assets path.
