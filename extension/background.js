// Adds a right-click menu item for selected text.
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "gl-check",
    title: "Check with GrammarLens",
    contexts: ["selection"],
  });
});

chrome.contextMenus.onClicked.addListener(async (info) => {
  if (info.menuItemId !== "gl-check" || !info.selectionText) return;
  await chrome.storage.local.set({ pendingText: info.selectionText.slice(0, 5000) });
  chrome.windows.create({
    url: chrome.runtime.getURL("popup.html?from=menu"),
    type: "popup",
    width: 460,
    height: 700,
  });
});
