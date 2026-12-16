const NOTIFICATION_EMAIL = 'debrahulnath981@gmail.com';
const PORTFOLIO_CONTACT = 'https://debrahulnath981.github.io/rahul-portfolio/#contact';
const SPREADSHEET_PROPERTY = 'PORTFOLIO_MESSAGES_SPREADSHEET_ID';
const MESSAGE_TAB = 'Messages';
const NOTIFICATION_COLUMN = 9;
const HEADERS = [
  'Request ID', 'Received', 'Name', 'Email', 'Organization',
  'Topic', 'Message', 'Related link', 'Email sent',
];
const TOPIC_LABELS = {
  opportunity: 'Employment and internships',
  collaboration: 'GIS and mapping collaboration',
  research: 'Research and academic projects',
  other: 'Professional introductions',
};
const FIELD_LIMITS = { name: 100, email: 254, organization: 140, topic: 20, message: 4000, link: 500 };
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

function setupPortfolioDelivery() {
  ScriptApp.requireAllScopes(ScriptApp.AuthMode.FULL);
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const properties = PropertiesService.getScriptProperties();
    const id = properties.getProperty(SPREADSHEET_PROPERTY);
    const spreadsheet = id
      ? SpreadsheetApp.openById(id)
      : SpreadsheetApp.create('Portfolio Messages');
    properties.setProperty(SPREADSHEET_PROPERTY, spreadsheet.getId());

    let sheet = spreadsheet.getSheetByName(MESSAGE_TAB);
    if (!sheet) {
      const firstTab = spreadsheet.getSheets()[0];
      sheet = firstTab.getLastRow() === 0 ? firstTab.setName(MESSAGE_TAB) : spreadsheet.insertSheet(MESSAGE_TAB);
    }
    if (!sheet.getLastRow()) {
      sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]).setFontWeight('bold');
      sheet.setFrozenRows(1);
    }

    const hasTrigger = ScriptApp.getProjectTriggers().some(
      trigger => trigger.getHandlerFunction() === 'retryPortfolioNotifications'
    );
    if (!hasTrigger) {
      ScriptApp.newTrigger('retryPortfolioNotifications').timeBased().everyMinutes(10).create();
    }
    console.log('Portfolio Messages: ' + spreadsheet.getUrl());
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  const id = PropertiesService.getScriptProperties().getProperty(SPREADSHEET_PROPERTY);
  return receipt_(id ? 'Portfolio message service is ready.' : 'Portfolio message setup is pending.');
}

function doPost(event) {
  const data = event && event.parameter;
  if (!data || event.contentLength > 65000) {
    return receipt_('Please open the portfolio to send your message.');
  }
  if (data.website) return receipt_('Your message was received.');

  const fields = {};
  for (const [name, maxLength] of Object.entries(FIELD_LIMITS)) {
    fields[name] = typeof data[name] === 'string' ? data[name].trim() : '';
    if (fields[name].length > maxLength) return receipt_('One of the fields is too long. Please check your message.');
  }
  const validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(fields.email);
  const validTopic = Object.prototype.hasOwnProperty.call(TOPIC_LABELS, fields.topic);
  const validLink = !fields.link || /^https?:\/\/[^\s]+$/i.test(fields.link);
  if (!fields.name || !validEmail || !validTopic || !fields.message || !validLink) {
    return receipt_('Please check your name, email, topic and message. An optional link must use HTTP or HTTPS.');
  }

  const id = UUID.test(data.request_id || '') ? data.request_id.toLowerCase() : Utilities.getUuid();
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
  } catch (error) {
    return receipt_('The form is busy. Please try sending your message again.');
  }

  try {
    const sheet = messageSheet_();
    const rowCount = sheet.getLastRow() - 1;
    const existing = rowCount > 0 && sheet.getRange(2, 1, rowCount, 1)
      .createTextFinder(id).matchEntireCell(true).findNext();
    if (!existing) {
      const details = [
        fields.name, fields.email, fields.organization, TOPIC_LABELS[fields.topic], fields.message, fields.link,
      ];
      sheet.appendRow([id, new Date(), ...details.map(safeCell_), 'Pending']);
      SpreadsheetApp.flush();
    }

    try {
      notifyOne_(sheet);
    } catch (error) {
      console.error('Portfolio email will be retried: ' + error.name);
    }
    return receipt_('Thank you. Your message was received by Rahul.');
  } catch (error) {
    console.error('Portfolio message save failed: ' + error.name);
    return receipt_('Your message could not be confirmed. Please try again or use the email on the Contact page.');
  } finally {
    lock.releaseLock();
  }
}

function retryPortfolioNotifications() {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    notifyOne_(messageSheet_());
  } finally {
    lock.releaseLock();
  }
}

function messageSheet_() {
  const id = PropertiesService.getScriptProperties().getProperty(SPREADSHEET_PROPERTY);
  if (!id) throw new Error('Run setupPortfolioDelivery first.');
  return SpreadsheetApp.openById(id).getSheetByName(MESSAGE_TAB);
}

function notifyOne_(sheet) {
  const count = sheet.getLastRow() - 1;
  if (count < 1 || MailApp.getRemainingDailyQuota() < 1) return;
  const pending = sheet.getRange(2, NOTIFICATION_COLUMN, count, 1)
    .createTextFinder('Pending').matchEntireCell(true).findNext();
  if (!pending) return;

  MailApp.sendEmail({
    to: NOTIFICATION_EMAIL,
    subject: 'New portfolio message',
    body: 'A visitor sent you a message through your portfolio.\n\nRead it in Portfolio Messages:\n'
      + sheet.getParent().getUrl() + '#gid=' + sheet.getSheetId(),
    name: 'Rahul Debnath Portfolio',
  });
  pending.setValue(new Date());
  SpreadsheetApp.flush();
}

function safeCell_(value) {
  return /^[=+\-@]/.test(value) ? "'" + value : value;
}

function receipt_(message) {
  const html = `<!doctype html>
<html lang="en">
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Portfolio message</title>
<style>
  body { margin: 0; padding: .9rem 1rem; background: #161522; color: #eeeafa;
    font: 1rem/1.5 system-ui, sans-serif; border: 1px solid #544772; border-radius: .6rem; }
  p { margin: 0 0 .5rem; }
  a { color: #d9caff; }
</style>
</head>
<body>
<p role="status">${message}</p>
<a href="${PORTFOLIO_CONTACT}" target="_top">Back to Contact</a>
</body>
</html>`;
  return HtmlService.createHtmlOutput(html).setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}
