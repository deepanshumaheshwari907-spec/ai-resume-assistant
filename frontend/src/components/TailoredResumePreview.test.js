import {
  getPdfLinkTarget,
  normalizeDegreeTitle,
  splitCertificationItems,
} from "./TailoredResumePreview";

describe("Tailored resume PDF helpers", () => {
  test("expands the confirmed B.Tech AIML abbreviation", () => {
    expect(normalizeDegreeTitle("B.Tech AIML")).toBe(
      "B.Tech in Artificial Intelligence & Machine Learning"
    );
  });

  test("keeps already complete degree titles unchanged", () => {
    const degree = "B.Tech in Artificial Intelligence & Machine Learning";
    expect(normalizeDegreeTitle(degree)).toBe(degree);
  });

  test("splits multiple certifications joined by a pipe", () => {
    expect(
      splitCertificationItems([
        "CS50's Introduction to AI with Python — Harvard | Python for Data Science, AI & Development — IBM / Coursera",
        "Machine Learning Crash Course — Google Developers",
      ])
    ).toEqual([
      "CS50's Introduction to AI with Python — Harvard",
      "Python for Data Science, AI & Development — IBM / Coursera",
      "Machine Learning Crash Course — Google Developers",
    ]);
  });

  test("creates safe targets for email, profile URLs, and phone numbers", () => {
    expect(getPdfLinkTarget("deepu@example.com")).toBe("mailto:deepu@example.com");
    expect(getPdfLinkTarget("linkedin.com/in/deepanshu-maheshwari/")).toBe(
      "https://linkedin.com/in/deepanshu-maheshwari/"
    );
    expect(getPdfLinkTarget("+91-9691771396")).toBe("tel:+919691771396");
    expect(getPdfLinkTarget("Indore, India")).toBe("");
  });
});
