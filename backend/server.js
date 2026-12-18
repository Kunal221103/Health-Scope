const express = require("express");
const cors = require("cors");
const multer = require("multer");
const axios = require("axios");
const FormData = require("form-data");

const app = express();
app.use(cors({ origin: ["http://localhost:5173", "http://127.0.0.1:5173"] }));
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 10 * 1024 * 1024 } });
app.get("/", (_req, res) => res.json({ status: "running", project: "Health Scope" }));
app.post("/analyze", upload.single("file"), async (req, res) => {
  if (!req.file) return res.status(400).json({ error: "No file uploaded" });
  try {
    const form = new FormData();
    form.append("file", req.file.buffer, req.file.originalname);
    const response = await axios.post("http://127.0.0.1:5000/analyze", form, {
      headers: form.getHeaders(), timeout: 90000
    });
    res.json(response.data);
  } catch {
    res.status(502).json({ error: "Report analysis service unavailable" });
  }
});
app.listen(3000, "127.0.0.1", () => console.log("Backend running at http://localhost:3000"));
