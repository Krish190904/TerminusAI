const express = require("express");
const path = require("path");

const app = express();
const PORT = process.env.PORT || 5173;

// static files
app.use(express.static(path.join(__dirname, "public")));

app.listen(PORT, () => {
  console.log(`Frontend running at http://localhost:${PORT}`);
  console.log(`Make sure backend is running at http://localhost:8000`);
});
