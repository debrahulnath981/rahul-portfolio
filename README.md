# Rahul Debnath Portfolio

GIS, remote sensing ও GeoAI পোর্টফোলিওর GitHub Pages সংস্করণ। একই GitHub অ্যাকাউন্টে `rahul-portfolio` নামে আলাদা repository ব্যবহার করুন।

## ১. Windows থেকে প্রথমবার প্রকাশ

1. ZIP extract করুন। যে ফোল্ডারে এই `README.md` ও `build.py` আছে, সেখানে PowerShell খুলুন।
2. [Git for Windows](https://git-scm.com/install/windows) এবং [GitHub CLI](https://cli.github.com/) ইনস্টল করুন। ইনস্টলের পরে নতুন PowerShell খুলুন। আগেই ইনস্টল থাকলে সরাসরি নিচের কমান্ড চালান। GitHub-এ সাইন ইন করার সময় আপনার `debrahulnath981` অ্যাকাউন্ট বেছে নিন।

   ```powershell
   gh auth login --hostname github.com --web --git-protocol https
   gh auth setup-git
   git init -b main
   git add .
   git commit -m "Add portfolio for GitHub Pages"
   gh repo create rahul-portfolio --public --source=. --remote=origin --push
   ```

   প্রথম commit-এ Git নাম ও ইমেইল চাইলে আপনার GitHub নাম এবং GitHub **Settings → Emails**-এ দেখানো commit email দিন। এরপর commit ও repository তৈরি করার কমান্ড আবার চালান। [GitHub CLI নির্দেশনা](https://cli.github.com/manual/gh_repo_create)

3. নতুন repository-তে **Settings → Pages → Build and deployment → Source → GitHub Actions** নির্বাচন করুন। এরপর **Actions → Publish portfolio → Run workflow → main** চালান। প্রকাশ সফল হলে **Settings → Pages**-এর লিংক খুলুন। `rahul-portfolio` নাম রাখলে ঠিকানা হবে [debrahulnath981.github.io/rahul-portfolio](https://debrahulnath981.github.io/rahul-portfolio/)। [GitHub Pages নির্দেশনা](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## ২. Contact মেসেজ Google Sheet ও Gmail-এ নিন

1. নিজের Google অ্যাকাউন্টে [Google Forms](https://forms.google.com/) থেকে **Blank form** খুলে নাম দিন **Message Rahul Debnath**। **Name** ও **Email** প্রশ্নের ধরন **Short answer** রাখুন। **Message** প্রশ্নের ধরন **Paragraph** রাখুন। তিনটিই **Required** করুন। Email প্রশ্নে **Response validation → Text → Email address** ব্যবহার করুন। চাইলে **Topic** ও **Organization** যোগ করুন।
2. **Settings → Presentation**-এ **View results summary** বন্ধ রাখুন, যাতে দর্শক অন্য কারও উত্তর দেখতে না পান। **Publish → Manage** থেকে **Anyone with the link**-কে responder access দিন। Google অ্যাকাউন্ট ছাড়াও ফর্ম পূরণের জন্য **Limit to 1 response** বন্ধ রাখুন। [Google Forms প্রকাশ ও শেয়ার](https://support.google.com/docs/answer/2839588)
3. ফর্মের **Responses** ট্যাব থেকে সবুজ Sheets আইকনে ক্লিক করে **Portfolio Messages** নামে নতুন spreadsheet তৈরি করুন। সেই Google Sheet-এর **Share → General access**-এ **Restricted** রাখুন। ফর্মের **Responses → ⋮ → Get email notifications for new responses** চালু করুন। [উত্তর ও ইমেইল নোটিফিকেশন](https://support.google.com/docs/answer/139706)
4. Form-এর **⋮ → Embed HTML** থেকে `src=`-এর ভেতরের URL কপি করুন। GitHub-এ `content/contact.json` খুলে পেন্সিল আইকনে ক্লিক করে **form_url**-এর খালি উদ্ধৃতির ভিতর URL-টি বসান। শুধু `https://docs.google.com/forms/d/e/…/viewform` থেকে শুরু হওয়া পূর্ণ আসল লিংকটি দিন। তারপর **Commit changes**। সাইটের Contact অংশে ফর্মটি দেখা যাবে। **Message Rahul** প্যানেল থেকেও ফর্ম খুলবে।
5. প্রকাশের পরে একটি private/incognito window দিয়ে সাইট খুলে পরীক্ষার মেসেজ পাঠান। Google Sheet-এ নতুন row ও Gmail-এ নোটিফিকেশন মিলিয়ে দেখুন। ফর্ম যুক্ত করার আগ পর্যন্ত Contact অংশে **Email Rahul** বোতাম থাকবে।

Google Sheet এই সংস্করণের নতুন মেসেজগুলোর রেকর্ড রাখবে। পুরনো হোস্টের মেসেজ থাকলে আলাদাভাবে সংরক্ষণ করুন।

## ৩. পরে GitHub থেকেই কীভাবে আপডেট করবেন

ফাইলের ছোট আপডেট করতে GitHub-এ ফাইল খুলে **পেন্সিল → Edit → Commit changes** চাপুন। নতুন ছবি বা PDF দিতে সংশ্লিষ্ট ফোল্ডারে **Add file → Upload files** চাপুন। `main`-এ commit হলে সাইট নিজে থেকে আবার build হবে। অবস্থা **Actions → Publish portfolio**-তে দেখা যাবে।

| কাজ | কোথায় করবেন |
| --- | --- |
| About বা পরিচয় বদল | `content/profile.json`-এ `summary`, `bio` ও Google-এর জন্য `search_description` |
| নতুন Certificate বা credential | ছবি/PDF `assets/documents/`-এ দিন। তারপর `content/profile.json`-এর `credentials` তালিকায় এন্ট্রি দিন |
| নতুন প্রজেক্ট বা কাজ | `content/portfolio.json`-এর `projects` তালিকায় আগের একটি এন্ট্রি কপি করে নতুন তথ্য ও আলাদা `slug` দিন। প্রজেক্টের ছবি থাকবে `assets/`-এ, PDF বা নথি থাকবে `assets/documents/`-এ |
| নতুন Publication | `content/profile.json`-এর `publications` তালিকায় বিষয়, শিরোনাম, লেখক ও DOI/জার্নাল লিংক দিন |
| Résumé বদল | নতুন PDF-টি `assets/documents/rahul-debnath-resume.pdf` নামেই আপলোড করুন। ওয়েবপেজের অভিজ্ঞতা বা শিক্ষাগত তথ্যও বদলালে `content/profile.json`-এর `experience` ও `education` সম্পাদনা করুন |
| হোমপেজে খবর বা সাম্প্রতিক আপডেট | `content/updates.json`-এ আগের একটি এন্ট্রির গঠন মেনে নতুন এন্ট্রি দিন |

উদাহরণ হিসেবে নতুন Certificate যোগ করার সময় `assets/documents/`-এ `qgis-certificate.pdf` আপলোড করে `credentials` তালিকায় এমন একটি এন্ট্রি দিন।

```json
{
  "category": "GIS & spatial computing",
  "title": "QGIS Training",
  "issuer": "Course provider",
  "date": "December 2026",
  "file": "/assets/documents/qgis-certificate.pdf"
}
```

দুটি এন্ট্রির মাঝখানে কমা দিন। `file`-এর পথ ও আপলোড করা ফাইলের নাম একই হতে হবে। নতুন কাজ, ছবি ও তার এন্ট্রি একসঙ্গে commit করতে চাইলে লোকাল repository-তে দুইটি পরিবর্তন করে তারপর push করুন।

## ৪. পরে rahuldebnath.info যুক্ত করুন

প্রথমে GitHub Pages-এর ঠিকানায় পেজ, ছবি, PDF এবং একটি test message যাচাই করুন। এরপর নতুন repository-তে **Settings → Pages → Custom domain**-এ `rahuldebnath.info` দিন এবং বর্তমান DNS provider-এ GitHub-এর নির্দেশিত website records বসান। ডোমেইনে অন্য সেবার TXT বা MX records থাকলে সেগুলো রেখে দিন। DNS check সফল হলে **Enforce HTTPS** চালু করুন। Custom domain যুক্ত করার পরে **Actions → Publish portfolio → Run workflow** আবার চালান, যাতে সাইটের canonical URL এবং sitemap চূড়ান্ত ডোমেইনে তৈরি হয়। [Custom domain সেটআপ](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)

## লোকাল যাচাই

Python 3 থেকে নিচের কমান্ডগুলো চালালে public পেজ, অভ্যন্তরীণ লিংক ও sitemap যাচাই হবে। GitHub Pages-এর প্রকাশের জন্য workflow এই কাজ নিজেই করে।

```powershell
py -3 build.py
py -3 tools/check_site.py
```
