use Config;
$ENV{'TEXINPUTS'} = '../../tex' . $Config{path_sep} . ($ENV{'TEXINPUTS'} // '') . $Config{path_sep};
