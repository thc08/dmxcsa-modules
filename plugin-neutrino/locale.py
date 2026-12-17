#!/usr/bin/env python3
# The translations of the Neutrino plugin, made from the .po files of the
# Enigma2 plugin, so that one set of translations (Weblate) serves both:
#   locale.py <po dir> <plugin folder>
# writes <plugin folder>/dmxcsamonitor/locale/<language>.lua for each .po and
# adds name.<language>= and desc.<language>= to <plugin folder>/dmxcsamonitor.cfg.
from glob import glob
from os import makedirs
from os.path import basename, join
from re import findall, finditer, sub
from sys import argv, exit, stderr

# the code of the .po file and the name Neutrino gives the language in its settings
LANGUAGES = {"de": "deutsch", "nl": "nederlands", "sk": "slovak"}
NAME = "dmxcsa Monitor"
DESCRIPTION = "Live status of the dmxcsa module"


class Locale:
	@staticmethod
	def unquote(lines):
		text = "".join(findall(r'"((?:[^"\\]|\\.)*)"', lines))
		return sub(r"\\(.)", lambda x: {"n": "\n", "t": "\t"}.get(x.group(1), x.group(1)), text)

	def read(self, path):
		with open(path, encoding="utf-8") as fd:
			text = fd.read()
		entries = {}
		for found in finditer(r'(?m)^msgid ((?:"[^\n]*"\n)+)msgstr ((?:"[^\n]*"\n?)+)', text):
			source, target = self.unquote(found.group(1)), self.unquote(found.group(2))
			if source and target:
				entries[source] = target
		return entries

	@staticmethod
	def quote(text):
		return '"{0}"'.format(text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n"))

	def write(self, path, entries):
		lines = ["-- made by locale.py from the .po file, do not edit", "return {"]
		lines += ["\t[{0}] = {1},".format(self.quote(x), self.quote(entries[x])) for x in sorted(entries)]
		lines.append("}")
		with open(path, "w", encoding="utf-8", newline="\n") as fd:
			fd.write("\n".join(lines) + "\n")

	def run(self, poDir, pluginDir):
		folder = join(pluginDir, "dmxcsamonitor", "locale")
		makedirs(folder, exist_ok=True)
		cfg = join(pluginDir, "dmxcsamonitor.cfg")
		with open(cfg, encoding="utf-8") as fd:
			lines = [x for x in fd.read().splitlines() if not x.startswith(("name.", "desc."))]
		for po in sorted(glob(join(poDir, "*.po"))):
			code = basename(po)[:-3]
			language = LANGUAGES.get(code)
			if not language:
				print("locale.py: Neutrino has no language for {0}, skipped".format(code), file=stderr)
				continue
			entries = self.read(po)
			self.write(join(folder, "{0}.lua".format(language)), entries)
			for key, text in (("name", NAME), ("desc", DESCRIPTION)):
				if entries.get(text, text) != text:
					lines.append("{0}.{1}={2}".format(key, language, entries[text]))
		with open(cfg, "w", encoding="utf-8", newline="\n") as fd:
			fd.write("\n".join(lines) + "\n")


if __name__ == "__main__":
	if len(argv) != 3:
		exit("usage: locale.py <po dir> <plugin folder>")
	Locale().run(argv[1], argv[2])
