<?php

eval('define("LEGACY", true);');
usort($rows, create_function('$a, $b', 'return strcmp($a["name"], $b["name"]);'));
