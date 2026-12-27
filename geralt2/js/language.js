// Static pages keep the PHP site's language preference for this browser session.
(() => {
    const url = new URL(location.href);
    const requested = url.searchParams.get("lang");
    const current = document.documentElement.lang;
    const savedEnglish = document.cookie.split("; ").includes("geralt_lang=en");
    const language = ["ru", "en"].includes(requested) ? requested
        : url.pathname === "/" && savedEnglish ? "en" : current;

    if (language !== current) {
        url.pathname = "/" + language + url.pathname.replace(/^\/(ru|en)\//, "/");
        url.searchParams.delete("lang");
        location.replace(url);
        return;
    }
    document.cookie = "geralt_lang=" + current + "; Path=/; SameSite=Lax";
})();
