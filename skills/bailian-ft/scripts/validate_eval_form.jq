select(($schema|length)==1 and $schema[0].scope==$scope and $schema[0].modelCode==$model
       and $schema[0].ancestorModelId==$base and ($schema[0].fields|type)=="array"
       and ($form|length)==1 and ($form[0]|type)=="object")
| ($schema[0].fields | INDEX(.key)) as $fields
| ($form[0] | with_entries(select(.value!=null and .value!=""))) as $v
| select(all($fields[] | select(.required==true) | .key; . as $key | $v|has($key)))
| select(all($v|to_entries[]; .key as $k | .value as $x | $fields[$k] as $f
    | $f!=null and ($f.editable!=false or $x==$f.default)
      and (if $f.type=="switch" then ($x|type)=="boolean"
           elif $f.type=="int" then ($x|type)=="number" and $x==($x|floor)
           elif $f.type=="float" then ($x|type)=="number"
           elif $k=="stop" then ($x|type)=="array" and all($x[]; type=="string")
           elif $k=="systemMessage" then ($x|type)=="string" and ($x|length)<=5000
           else true end)
      and (if ($x|type)=="number" and ($f.range|type)=="array" and ($f.range|length)==2 then
            ($x>$f.range[0] or ($x==$f.range[0] and $f.leftRange!="exclude")) and
            ($x<$f.range[1] or ($x==$f.range[1] and $f.rightRange!="exclude")) else true end)
      and (if $f.type=="select" or $f.type=="buttonRadio" or $f.type=="sizeButtonRadio" then
            ($f.options // $f.supportValues // [] | map(if type=="object" then .value else . end))
            | if length==0 then ($f|has("default")) and $x==$f.default else index($x)!=null end
           else true end)))
| ($v | del(.systemMessage)) as $p
| (if ($p|length)>0 then {modelParam:($p|tojson)} else {} end)
  + (if ($v|has("systemMessage")) then {systemMessage:$v.systemMessage} else {} end)
