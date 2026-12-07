---
title: "OpenWRT Init Scripts"
date: 2019-12-12T17:14:00+08:00
lastmod: 2020-11-26T09:15:00+08:00
draft: false
categories: ["OpenWRT"]
cnblogsId: 12030395
cnblogsUrl: "https://www.cnblogs.com/sudochen/p/12030395.html"
cnblogsMarkdown: true
---

# Init Scripts

<div class="level1">

<a href="https://en.wikipedia.org/wiki/Init" class="interwiki iw_wp" title="https://en.wikipedia.org/wiki/Init">Init</a> scripts configure the <a href="https://en.wikipedia.org/wiki/Daemon_(computing)" class="interwiki iw_wp" title="https://en.wikipedia.org/wiki/Daemon_(computing)">daemons</a> of the Linux system. Init scripts are run to start required processes as part of the <a href="https://openwrt.org/docs/techref/process.boot" class="wikilink1" title="docs:techref:process.boot">boot process</a>. In OpenWrt init is implemented with init.d. The init process that calls the scripts at boot time is provided by <a href="https://openwrt.org/docs/techref/process.boot#busybox_init" class="wikilink1" title="docs:techref:process.boot">Busybox</a>. This article explains how init.d scripts work and how to create them. Note that this is mostly equivalent to other init.d implementations and in-depth documentation can be found elsewhere.

</div>

## Example Init Script

<div class="level2">

Init scripts are explained best by example. Suppose we have a daemon we want to handle by init.d. We create a file `/etc/init.d/example`, which as a bare minimum looks as follows:

```bash
Code #!/bin/sh /etc/rc.common # Example script # Copyright (C) 2007 OpenWrt.org START=10 STOP=15 start() {
echo start # commands to launch application
} stop() {
echo stop # commands to kill application
}
```

This init script is just a shell script. The first line is a <a href="https://en.wikipedia.org/wiki/Shebang_(Unix)" class="interwiki iw_wp" title="https://en.wikipedia.org/wiki/Shebang_(Unix)">shebang line</a> that uses <a href="https://openwrt.org/docs/guide-user/base-system/notuci.config#etcrccommon" class="wikilink1" title="docs:guide-user:base-system:notuci.config"><code>/etc/rc.common</code></a> as a wrapper to provide its main and default functionality and to check the script prior to execution.

<img src="https://openwrt.org/lib/images/smileys/icon_exclaim.gif" class="icon" alt=":!:" /> Look inside `rc.common` to understand its functionality.

By this `rc.common` template, the available commands for an init scripts are as follows:

```text
      start   Start the service
      stop    Stop the service
      restart Restart the service
      reload  Reload configuration files (or restart if that fails)
      enable  Enable service autostart
      disable Disable service autostart
```

All these arguments can be passed to the script when run. For example, to restart the service call it with `restart`:

``` c
root@OpenWrt:/# /etc/init.d/example restart
```

The script's necessary `start()` and `stop()` functions determine the core steps necessary to start and stop this service.

- <div class="li">

  **start()** - these commands will be run when it is called with 'start' as its parameter.

  </div>

- <div class="li">

  **stop()** - these commands will be run when it is called with 'stop' as its parameter.

  </div>

The `START=` and `STOP=` lines determine at which point in the <a href="https://openwrt.org/docs/techref/process.boot#init" class="wikilink1" title="docs:techref:process.boot">init sequence</a> this script gets executed. At boot time `init.d` just starts executing scripts it finds in `/etc/rc.d` according to their file names. The init scripts can be placed here as symbolic links to the `init.d` scripts in `/etc/init.d/`. Using <a href="https://openwrt.org/docs/techref/initscripts#enable_and_disable" class="wikilink1" title="docs:techref:initscripts ↵">the enable and disable commands</a> this is done automatically. In this case:

- <div class="li">

  **`START=10`** - this means the file will be symlinked as /etc/rc.d/S10example - in other words, it will start after the init scripts with START=9 and below, but before START=11 and above.

  </div>

- <div class="li">

  **`STOP=15`** - this means the file will be symlinked as /etc/rc.d/K15example - this means it will be stopped after the init scripts with STOP=14 and below, but before STOP=16 and above. This is optional.

  </div>

<img src="https://openwrt.org/lib/images/smileys/icon_exclaim.gif" class="icon" alt=":!:" /> If multiple init scripts have the same start value, the call order is determined by the alphabetical order of the init script's names.

<img src="https://openwrt.org/lib/images/smileys/icon_exclaim.gif" class="icon" alt=":!:" /> Don't forget to make sure the script has execution permission, by running `chmod +x /etc/init.d/example`.

<img src="https://openwrt.org/lib/images/smileys/icon_exclaim.gif" class="icon" alt=":!:" /> START and STOP values should fall in the range 1-99 as they are run alphabetically meaning 100 would execute after 10.

<img src="https://openwrt.org/lib/images/smileys/icon_exclaim.gif" class="icon" alt=":!:" /> OpenWrt will run the initscript **in the host system during build** (currently using actions “enable” or “disable”), and it must correctly deal with that special case without undue side-effects. Refer to the “enable and disable” section below for more on this pitfall.

If you add a section like the one below:

``` c
boot() {
        echo boot
        # commands to run on boot
}
```

In that case these commands will be run on boot, instead of those in the `start()` section, which is normally run at boot when ` boot()` is not defined. This is handy for things that need to be done on boot, but not every time the program it calls has to restart.

You can add your own custom commands by using the EXTRA_COMMANDS variable, and provide help for those commands with the EXTRA_HELP variable, then adding sections for each of your custom commands:

``` c
Code
EXTRA_COMMANDS="custom"
EXTRA_HELP="        custom  Help for the custom command"

custom() {
        echo "custom command"
        # do your custom stuff
}
```

If you run the script with this code added, with no parameters, this is what you'll see:

``` c
root@OpenWrt:/# /etc/init.d/example
Syntax: /etc/init.d/example [command]

Available commands:
        start   Start the service
        stop    Stop the service
        restart Restart the service
        reload  Reload configuration files (or restart if that fails)
        enable  Enable service autostart
        disable Disable service autostart
        custom  Help for the custom command
```

If you have multiple custom commands to add, you can add help text for each of them:

```bash
Code
EXTRA_COMMANDS="custom1 custom2 custom3"
EXTRA_HELP=<<EOF
        custom1 Help for the custom1 command
        custom2 Help for the custom2 command
        custom3 Help for the custom3 command
EOF

custom1 () {
        echo "custom1"
        # do the stuff for custom1
}
custom2 () {
        echo "custom2"
        # do the stuff for custom2
}
custom3 () {
        echo "custom3"
        # do the stuff for custom3
}
```
</div>

## Enable and disable

<div class="level2">

In order to automatically start the init script on boot, it must be installed into /etc/rc.d/ (see above). On recent versions of OpenWrt, the build system will attempt to “enable” and/or “disable” initscripts during package install and removal by itself (refer to default_postinst() and default_prerm() in /lib/functions.sh from package base-files – this thing is utterly undocumented, including how to AVOID the automatic behavior where unwanted), and it will “enable” the initscripts on packages *included* in the ROM images during build, see below.

<img src="https://openwrt.org/lib/images/smileys/icon_exclaim.gif" class="icon" alt=":!:" /> WARNING <img src="https://openwrt.org/lib/images/smileys/icon_exclaim.gif" class="icon" alt=":!:" /> OpenWrt initscripts **will be run** while building OpenWrt images (when installing packages in what will become a ROM image) in the **host system** (right now, for actions “*enable*” and “*disable*”). **They must not fail, or have undesired side-effects in that situation.** When being run by the build system, environment variable **${IPKG_INSTROOT}** will be set to the working directory being used. On the “target system”, that environment variable will be empty/unset. Refer to “/lib/functions.sh” and also to “/etc/rc.common” in package “base-files” for the nasty details.

Invoke the “enable” command to run the initscript on boot:

``` c
root@OpenWrt:/# /etc/init.d/example enable
```

This will create one or more symlinks in `/etc/rc.d/` which automatically execute at boot time (see <a href="https://openwrt.org/docs/techref/process.boot" class="wikilink1" title="docs:techref:process.boot">Boot process</a>)) and shutdown. This makes the application behave as a system service, by starting when the device boots and stopping at shutdown, as configured in the init.d script.

To disable the script, use the “disable” command:

``` c
root@OpenWrt:/# /etc/init.d/example disable
```

</div>
